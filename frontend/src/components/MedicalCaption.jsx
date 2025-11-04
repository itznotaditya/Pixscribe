import { useState } from 'react'
import { Upload, X, Loader2, AlertTriangle, FileText, Copy, Check } from 'lucide-react'

export default function MedicalCaption() {
  const [image, setImage] = useState(null)
  const [imagePreview, setImagePreview] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [format, setFormat] = useState('standard')
  const [modality, setModality] = useState('auto')
  const [region, setRegion] = useState('auto')
  const [copied, setCopied] = useState(false)

  const formats = [
    { value: 'brief', label: 'Brief', desc: 'One sentence' },
    { value: 'standard', label: 'Standard', desc: 'Paragraph' },
    { value: 'detailed', label: 'Detailed', desc: 'Structured report' },
    { value: 'educational', label: 'Educational', desc: 'Teaching format' }
  ]

  const modalities = [
    { value: 'auto', label: 'Auto-detect' },
    { value: 'x-ray', label: 'X-ray' },
    { value: 'ct', label: 'CT Scan' },
    { value: 'mri', label: 'MRI' },
    { value: 'ultrasound', label: 'Ultrasound' },
    { value: 'other', label: 'Other' }
  ]

  const regions = [
    { value: 'auto', label: 'Auto-detect' },
    { value: 'chest', label: 'Chest/Thorax' },
    { value: 'abdomen', label: 'Abdomen' },
    { value: 'brain', label: 'Brain/Head' },
    { value: 'spine', label: 'Spine' },
    { value: 'extremities', label: 'Extremities' },
    { value: 'other', label: 'Other' }
  ]

  const handleImageUpload = (file) => {
    if (!file) {
      setImage(null)
      setImagePreview(null)
      setResult(null)
      setError(null)
      return
    }

    if (!file.type.startsWith('image/')) {
      setError('Please upload a valid image file')
      return
    }

    setImage(file)
    setError(null)
    setResult(null)

    const reader = new FileReader()
    reader.onload = (e) => setImagePreview(e.target.result)
    reader.readAsDataURL(file)
  }

  const handleFileChange = (e) => {
    const file = e.target.files?.[0]
    if (file) {
      handleImageUpload(file)
    }
  }

  const handleAnalyze = async () => {
    if (!image) {
      setError('Please upload an image first')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const reader = new FileReader()
      reader.onload = async (e) => {
        try {
          const base64Image = e.target.result

          const requestData = {
            image: base64Image,
            format: format,
            ...(modality !== 'auto' && { modality }),
            ...(region !== 'auto' && { region })
          }

          const response = await fetch('http://localhost:5000/api/caption/medical', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
          })

          if (!response.ok) {
            const errorData = await response.json().catch(() => ({ error: 'Unknown error' }))
            throw new Error(errorData.error || `Server error: ${response.status}`)
          }

          const data = await response.json()

          if (data.success) {
            setResult(data)
          } else {
            throw new Error(data.error || 'Failed to analyze image')
          }
        } catch (err) {
          console.error('Medical analysis error:', err)
          setError(err.message || 'Failed to analyze image')
        } finally {
          setLoading(false)
        }
      }
      reader.readAsDataURL(image)
    } catch (err) {
      console.error('File read error:', err)
      setError('Failed to read image file')
      setLoading(false)
    }
  }

  const handleCopy = async () => {
    await navigator.clipboard.writeText(result.description)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6 animate-fadeIn">
      {/* Image Upload */}
      <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl shadow-2xl p-8 animate-scaleIn">
        <h2 className="text-2xl font-bold text-white mb-6 flex items-center gap-2">
          <FileText className="w-7 h-7 text-blue-300" />
          Upload Medical Image
        </h2>

        {imagePreview ? (
          <div className="relative max-w-2xl mx-auto">
            <img
              src={imagePreview}
              alt="Medical preview"
              className="w-full h-auto max-h-96 object-contain rounded-2xl border-2 border-white/20 shadow-2xl bg-gray-50"
            />
            <button
              type="button"
              onClick={() => handleImageUpload(null)}
              className="absolute top-4 right-4 bg-gradient-to-r from-red-500 to-red-600 text-white p-3 rounded-full hover:from-red-600 hover:to-red-700 transition-all duration-300 shadow-lg hover:shadow-xl hover:scale-110 transform"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        ) : (
          <label className="block cursor-pointer">
            <input
              type="file"
              accept="image/*"
              onChange={handleFileChange}
              className="hidden"
            />
            <div className="border-2 border-dashed border-white/30 rounded-2xl p-12 text-center hover:border-blue-400 hover:bg-white/10 transition-all duration-300 bg-white/5 backdrop-blur-sm group">
              <Upload className="w-16 h-16 mx-auto mb-6 text-blue-300 group-hover:text-blue-400 group-hover:scale-110 transition-all duration-300" />
              <p className="text-white text-lg mb-2 font-bold">Click to upload medical image</p>
              <p className="text-blue-200 text-sm">PNG, JPG, DICOM up to 10MB</p>
            </div>
          </label>
        )}
      </div>

      {/* Settings */}
      {image && !result && (
        <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl p-8 shadow-2xl animate-slideUp">
          <h3 className="text-2xl font-bold text-white mb-6">Analysis Settings</h3>

          <div className="grid md:grid-cols-3 gap-4 mb-6">
            {/* Format */}
            <div>
              <label className="block text-base font-bold text-white mb-3">
                Description Format
              </label>
              <select
                value={format}
                onChange={(e) => setFormat(e.target.value)}
                className="w-full p-3 bg-slate-800 border-2 border-white/20 rounded-xl text-white font-medium focus:border-blue-400 focus:outline-none"
              >
                {formats.map(f => (
                  <option key={f.value} value={f.value} className="bg-slate-800 text-white">
                    {f.label} - {f.desc}
                  </option>
                ))}
              </select>
            </div>

            {/* Modality */}
            <div>
              <label className="block text-base font-bold text-white mb-3">
                Imaging Modality
              </label>
              <select
                value={modality}
                onChange={(e) => setModality(e.target.value)}
                className="w-full p-3 bg-slate-800 border-2 border-white/20 rounded-xl text-white font-medium focus:border-blue-400 focus:outline-none"
              >
                {modalities.map(m => (
                  <option key={m.value} value={m.value} className="bg-slate-800 text-white">{m.label}</option>
                ))}
              </select>
            </div>

            {/* Region */}
            <div>
              <label className="block text-base font-bold text-white mb-3">
                Anatomical Region
              </label>
              <select
                value={region}
                onChange={(e) => setRegion(e.target.value)}
                className="w-full p-3 bg-slate-800 border-2 border-white/20 rounded-xl text-white font-medium focus:border-blue-400 focus:outline-none"
              >
                {regions.map(r => (
                  <option key={r.value} value={r.value} className="bg-slate-800 text-white">{r.label}</option>
                ))}
              </select>
            </div>
          </div>

          <button
            onClick={handleAnalyze}
            disabled={loading}
            className="w-full bg-gradient-to-r from-blue-600 to-blue-700 text-white px-8 py-4 rounded-xl font-bold hover:from-blue-700 hover:to-blue-800 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-3 shadow-lg shadow-blue-500/50 hover:shadow-xl hover:shadow-blue-500/60 hover:scale-105 transform"
          >
            {loading ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                Analyzing Medical Image...
              </>
            ) : (
              <>
                <FileText className="w-5 h-5" />
                Generate Description
              </>
            )}
          </button>
        </div>
      )}

      {/* Results */}
      {result && (
        <div className="space-y-4">
          {/* Metadata */}
          <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl p-6 shadow-xl animate-slideUp">
            <div className="flex flex-wrap gap-3">
              <span className="bg-blue-500/20 text-blue-200 px-4 py-2 rounded-full text-sm font-bold backdrop-blur-sm">
                Modality: {result.modality.toUpperCase()}
              </span>
              <span className="bg-green-500/20 text-green-200 px-4 py-2 rounded-full text-sm font-bold backdrop-blur-sm">
                Region: {result.region.charAt(0).toUpperCase() + result.region.slice(1)}
              </span>
              <span className="bg-purple-500/20 text-purple-200 px-4 py-2 rounded-full text-sm font-bold backdrop-blur-sm">
                Format: {result.format.charAt(0).toUpperCase() + result.format.slice(1)}
              </span>
            </div>
          </div>

          {/* Description */}
          <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl p-8 shadow-2xl animate-slideUp">
            <div className="flex items-start justify-between mb-6">
              <h3 className="text-2xl font-bold text-white">Descriptive Analysis</h3>
              <button
                onClick={handleCopy}
                className="bg-gradient-to-r from-blue-500 to-blue-600 text-white px-4 py-2 rounded-xl text-sm font-bold hover:from-blue-600 hover:to-blue-700 transition-all duration-300 flex items-center gap-2 shadow-lg hover:shadow-xl hover:scale-105 transform"
              >
                {copied ? (
                  <>
                    <Check className="w-4 h-4" />
                    Copied!
                  </>
                ) : (
                  <>
                    <Copy className="w-4 h-4" />
                    Copy
                  </>
                )}
              </button>
            </div>
            
            <div className="bg-white/5 backdrop-blur-sm rounded-xl p-6 mb-6">
              <pre className="text-white text-base leading-relaxed whitespace-pre-wrap font-sans">
                {result.description}
              </pre>
            </div>

            {/* Disclaimer in results */}
            <div className="bg-red-500/20 border border-red-400/50 rounded-xl p-4 backdrop-blur-sm">
              <p className="text-red-200 text-sm leading-relaxed font-medium">
                {result.disclaimer}
              </p>
            </div>
          </div>

          {/* Actions */}
          <button
            onClick={() => {
              setResult(null)
              setImage(null)
              setImagePreview(null)
            }}
            className="w-full bg-white/10 text-white px-8 py-4 rounded-xl font-bold hover:bg-white/20 transition-all duration-300 backdrop-blur-sm shadow-lg hover:shadow-xl hover:scale-105 transform"
          >
            Analyze Another Image
          </button>
        </div>
      )}

      {/* Error Display */}
      {error && (
        <div className="bg-gradient-to-r from-red-500/20 to-red-600/20 backdrop-blur-md border border-red-400/50 rounded-xl p-6 text-white shadow-xl animate-slideDown">
          <p className="font-bold text-lg">{error}</p>
        </div>
      )}
    </div>
  )
}

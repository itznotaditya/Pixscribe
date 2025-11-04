import { useState } from 'react'
import { Upload, X, Loader2, Film, Clock, MessageSquare } from 'lucide-react'

export default function VideoCaption() {
  const [video, setVideo] = useState(null)
  const [videoPreview, setVideoPreview] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [numFrames, setNumFrames] = useState(5)
  const [captionStyle, setCaptionStyle] = useState('summary')

  const handleVideoUpload = (file) => {
    if (!file) {
      setVideo(null)
      setVideoPreview(null)
      setResult(null)
      setError(null)
      return
    }

    // Validate file type
    if (!file.type.startsWith('video/')) {
      setError('Please upload a valid video file')
      return
    }

    // Validate file size (max 100MB)
    if (file.size > 100 * 1024 * 1024) {
      setError('Video file too large. Maximum size is 100MB')
      return
    }

    setVideo(file)
    setError(null)
    setResult(null)

    // Create video preview URL
    const url = URL.createObjectURL(file)
    setVideoPreview(url)
  }

  const handleFileChange = (e) => {
    const file = e.target.files?.[0]
    if (file) {
      handleVideoUpload(file)
    }
  }

  const handleGenerate = async () => {
    if (!video) {
      setError('Please upload a video first')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const formData = new FormData()
      formData.append('video', video)
      formData.append('num_frames', numFrames.toString())
      formData.append('caption_style', captionStyle)

      console.log('Sending video for analysis...', {
        filename: video.name,
        size: video.size,
        frames: numFrames,
        style: captionStyle
      })

      const response = await fetch('http://localhost:5000/api/caption/video', {
        method: 'POST',
        body: formData
      })

      console.log('Response status:', response.status)

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: 'Unknown error' }))
        throw new Error(errorData.error || `Server error: ${response.status}`)
      }

      const data = await response.json()
      console.log('Video caption result:', data)

      if (data.success) {
        setResult(data)
      } else {
        throw new Error(data.error || 'Failed to generate caption')
      }
    } catch (err) {
      console.error('Video caption error:', err)
      setError(err.message || 'Failed to generate caption')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6 animate-fadeIn">
      {/* Video Upload */}
      <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl shadow-2xl p-8 animate-scaleIn">
        <h2 className="text-2xl font-bold text-white mb-6 flex items-center gap-2">
          <Film className="w-7 h-7 text-blue-300" />
          Upload Video
        </h2>

        {videoPreview ? (
          <div className="relative max-w-2xl mx-auto">
            <video
              src={videoPreview}
              controls
              className="w-full h-auto max-h-96 rounded-2xl border-2 border-white/20 shadow-2xl"
            />
            <button
              type="button"
              onClick={() => handleVideoUpload(null)}
              className="absolute top-4 right-4 bg-gradient-to-r from-red-500 to-red-600 text-white p-3 rounded-full hover:from-red-600 hover:to-red-700 transition-all duration-300 shadow-lg hover:shadow-xl hover:scale-110 transform"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        ) : (
          <label className="block cursor-pointer">
            <input
              type="file"
              accept="video/*"
              onChange={handleFileChange}
              className="hidden"
            />
            <div className="border-2 border-dashed border-white/30 rounded-2xl p-12 text-center hover:border-blue-400 hover:bg-white/10 transition-all duration-300 bg-white/5 backdrop-blur-sm group">
              <Upload className="w-16 h-16 mx-auto mb-6 text-blue-300 group-hover:text-blue-400 group-hover:scale-110 transition-all duration-300" />
              <p className="text-white text-lg mb-2 font-bold">Click to upload video</p>
              <p className="text-blue-200 text-sm">MP4, MOV, AVI up to 100MB</p>
            </div>
          </label>
        )}
      </div>

      {/* Settings */}
      {video && !result && (
        <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl p-8 shadow-2xl animate-slideUp">
          <h3 className="text-2xl font-bold text-white mb-6 flex items-center gap-2">
            <MessageSquare className="w-7 h-7 text-blue-300" />
            Caption Settings
          </h3>

          <div className="grid md:grid-cols-2 gap-4 mb-6">
            {/* Number of Frames */}
            <div>
              <label className="block text-base font-bold text-white mb-3 flex items-center gap-2">
                <Clock className="w-5 h-5 text-blue-300" />
                Frames to Analyze: {numFrames}
              </label>
              <input
                type="range"
                min="3"
                max="10"
                value={numFrames}
                onChange={(e) => setNumFrames(parseInt(e.target.value))}
                className="w-full"
              />
              <p className="text-sm text-blue-200 mt-2">More frames = more detailed analysis</p>
            </div>

            {/* Caption Style */}
            <div>
              <label className="block text-base font-bold text-white mb-3 flex items-center gap-2">
                <MessageSquare className="w-5 h-5 text-blue-300" />
                Caption Style
              </label>
              <select
                value={captionStyle}
                onChange={(e) => setCaptionStyle(e.target.value)}
                className="w-full p-3 bg-slate-800 border-2 border-white/20 rounded-xl text-white font-medium focus:border-blue-400 focus:outline-none"
                style={{
                  backgroundImage: 'linear-gradient(to bottom, rgba(30, 41, 59, 0.95), rgba(15, 23, 42, 0.95))'
                }}
              >
                <option value="summary" className="bg-slate-800 text-white">Summary (2-3 sentences)</option>
                <option value="detailed" className="bg-slate-800 text-white">Detailed (Full paragraph)</option>
                <option value="social" className="bg-slate-800 text-white">Social Media (Instagram ready)</option>
              </select>
            </div>
          </div>

          <button
            onClick={handleGenerate}
            disabled={loading}
            className="w-full bg-gradient-to-r from-blue-600 to-blue-700 text-white px-8 py-4 rounded-xl font-bold hover:from-blue-700 hover:to-blue-800 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-3 shadow-lg shadow-blue-500/50 hover:shadow-xl hover:shadow-blue-500/60 hover:scale-105 transform"
          >
            {loading ? (
              <>
                <Loader2 className="w-6 h-6 animate-spin" />
                Analyzing Video...
              </>
            ) : (
              <>
                <Film className="w-6 h-6" />
                Generate Caption
              </>
            )}
          </button>
        </div>
      )}

      {/* Results */}
      {result && (
        <div className="space-y-4">
          {/* Video Caption */}
          <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl p-8 shadow-2xl animate-slideUp">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-2xl font-bold text-white flex items-center gap-2">
                <MessageSquare className="w-6 h-6 text-blue-300" />
                {captionStyle === 'summary' && 'Video Summary'}
                {captionStyle === 'detailed' && 'Detailed Description'}
                {captionStyle === 'social' && 'Social Media Caption'}
              </h3>
              <span className="text-sm text-blue-200 bg-white/10 px-4 py-2 rounded-full font-bold backdrop-blur-sm">
                {result.num_frames_analyzed} frames analyzed
              </span>
            </div>
            
            <p className="text-white text-lg leading-relaxed mb-8 font-medium">
              {result.caption}
            </p>

            <div className="flex gap-3">
              <button
                onClick={() => navigator.clipboard.writeText(result.caption)}
                className="bg-gradient-to-r from-blue-500 to-blue-600 text-white px-6 py-3 rounded-xl text-sm font-bold hover:from-blue-600 hover:to-blue-700 transition-all duration-300 flex items-center gap-2 shadow-lg hover:shadow-xl hover:scale-105 transform"
              >
                Copy Caption
              </button>
              
              <button
                onClick={() => {
                  setResult(null)
                }}
                className="bg-white/10 text-white px-6 py-3 rounded-xl text-sm font-bold hover:bg-white/20 transition-all duration-300 backdrop-blur-sm shadow-lg hover:shadow-xl hover:scale-105 transform"
              >
                Try Different Style
              </button>
            </div>
          </div>

          {/* Generate Another */}
          <button
            onClick={() => {
              setResult(null)
              setVideo(null)
              setVideoPreview(null)
            }}
            className="w-full bg-white/10 text-white px-8 py-4 rounded-xl font-bold hover:bg-white/20 transition-all duration-300 backdrop-blur-sm shadow-lg hover:shadow-xl hover:scale-105 transform"
          >
            Analyze Another Video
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

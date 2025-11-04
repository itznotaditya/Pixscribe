import { Upload, X } from 'lucide-react'

export default function ImageUpload({ onImageUpload, imagePreview }) {
  const handleFileChange = (e) => {
    const file = e.target.files?.[0]
    if (file) {
      onImageUpload(file)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    const file = e.dataTransfer.files?.[0]
    if (file && file.type.startsWith('image/')) {
      onImageUpload(file)
    }
  }

  const handleDragOver = (e) => {
    e.preventDefault()
  }

  return (
    <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl shadow-2xl p-8 animate-scaleIn">
      <h2 className="text-2xl font-bold text-white mb-6 flex items-center gap-2">
        <Upload className="w-7 h-7 text-blue-300" />
        Upload Image
      </h2>
      
      {imagePreview ? (
        <div className="relative max-w-md mx-auto group">
          <img 
            src={imagePreview} 
            alt="Preview" 
            className="w-full h-auto max-h-96 object-contain rounded-2xl border-2 border-white/20 shadow-2xl"
          />
          <button
            type="button"
            onClick={() => onImageUpload(null)}
            className="absolute top-4 right-4 bg-gradient-to-r from-red-500 to-red-600 text-white p-3 rounded-full hover:from-red-600 hover:to-red-700 transition-all duration-300 shadow-lg hover:shadow-xl hover:scale-110 transform opacity-0 group-hover:opacity-100"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
      ) : (
        <label 
          className="block cursor-pointer"
          onDrop={handleDrop}
          onDragOver={handleDragOver}
        >
          <input
            type="file"
            accept="image/*"
            onChange={handleFileChange}
            className="hidden"
          />
          <div className="border-2 border-dashed border-white/30 rounded-2xl p-12 text-center hover:border-blue-400 hover:bg-white/10 transition-all duration-300 bg-white/5 backdrop-blur-sm group">
            <Upload className="w-16 h-16 mx-auto mb-6 text-blue-300 group-hover:text-blue-400 group-hover:scale-110 transition-all duration-300" />
            <p className="text-white text-lg mb-2 font-bold">Click to upload or drag and drop</p>
            <p className="text-blue-200 text-sm">PNG, JPG, GIF up to 10MB</p>
          </div>
        </label>
      )}
    </div>
  )
}

import { useState } from 'react'
import { Upload, X, Loader2, Video, Clock, AlertTriangle, Activity, Eye } from 'lucide-react'

export default function SurveillanceCaption() {
  const [video, setVideo] = useState(null)
  const [videoPreview, setVideoPreview] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [intervalSeconds, setIntervalSeconds] = useState(10)
  const [focus, setFocus] = useState('general')
  const [skipIdle, setSkipIdle] = useState(true)

  const handleVideoUpload = (file) => {
    if (!file) {
      setVideo(null)
      setVideoPreview(null)
      setResult(null)
      setError(null)
      return
    }

    if (!file.type.startsWith('video/')) {
      setError('Please upload a valid video file')
      return
    }

    if (file.size > 100 * 1024 * 1024) {
      setError('Video file too large. Maximum size is 100MB')
      return
    }

    setVideo(file)
    setError(null)
    setResult(null)

    const url = URL.createObjectURL(file)
    setVideoPreview(url)
  }

  const handleFileChange = (e) => {
    const file = e.target.files?.[0]
    if (file) {
      handleVideoUpload(file)
    }
  }

  const handleAnalyze = async () => {
    if (!video) {
      setError('Please upload a video first')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const formData = new FormData()
      formData.append('video', video)
      formData.append('interval_seconds', intervalSeconds.toString())
      formData.append('focus', focus)
      formData.append('skip_idle', skipIdle.toString())

      console.log('Analyzing surveillance video...', {
        filename: video.name,
        interval: intervalSeconds,
        focus,
        skipIdle
      })

      const response = await fetch('http://localhost:5000/api/caption/surveillance', {
        method: 'POST',
        body: formData
      })

      console.log('Response status:', response.status)

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: 'Unknown error' }))
        throw new Error(errorData.error || `Server error: ${response.status}`)
      }

      const data = await response.json()
      console.log('Surveillance result:', data)

      if (data.success) {
        setResult(data)
      } else {
        throw new Error(data.error || 'Failed to analyze video')
      }
    } catch (err) {
      console.error('Surveillance error:', err)
      setError(err.message || 'Failed to analyze video')
    } finally {
      setLoading(false)
    }
  }

  const getCategoryIcon = (category) => {
    switch (category) {
      case 'alert':
        return <AlertTriangle className="w-4 h-4 text-red-500" />
      case 'activity':
        return <Activity className="w-4 h-4 text-blue-500" />
      case 'idle':
        return <Clock className="w-4 h-4 text-gray-400" />
      default:
        return <Eye className="w-4 h-4 text-slate-600" />
    }
  }

  const getCategoryColor = (category) => {
    switch (category) {
      case 'alert':
        return 'bg-red-500/20 border-red-400/50'
      case 'activity':
        return 'bg-blue-500/20 border-blue-400/50'
      case 'idle':
        return 'bg-white/5 border-white/20'
      default:
        return 'bg-white/10 border-white/30'
    }
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6 animate-fadeIn">
      {/* Video Upload */}
      <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl shadow-2xl p-8 animate-scaleIn">
        <h2 className="text-2xl font-bold text-white mb-6 flex items-center gap-2">
          <Video className="w-7 h-7 text-blue-300" />
          Upload Surveillance Video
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
              <p className="text-white text-lg mb-2 font-bold">Click to upload surveillance video</p>
              <p className="text-blue-200 text-sm">MP4, MOV, AVI up to 100MB</p>
            </div>
          </label>
        )}
      </div>

      {/* Settings */}
      {video && !result && (
        <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl p-8 shadow-2xl animate-slideUp">
          <h3 className="text-2xl font-bold text-white mb-6">Analysis Settings</h3>

          <div className="grid md:grid-cols-3 gap-4 mb-6">
            {/* Interval */}
            <div>
              <label className="block text-base font-bold text-white mb-3 flex items-center gap-2">
                <Clock className="w-5 h-5 text-blue-300" />
                Scan Interval: {intervalSeconds}s
              </label>
              <input
                type="range"
                min="5"
                max="30"
                step="5"
                value={intervalSeconds}
                onChange={(e) => setIntervalSeconds(parseInt(e.target.value))}
                className="w-full"
              />
              <p className="text-sm text-blue-200 mt-2">Lower = more detailed</p>
            </div>

            {/* Focus */}
            <div>
              <label className="block text-base font-bold text-white mb-3 flex items-center gap-2">
                <Eye className="w-5 h-5 text-blue-300" />
                Focus Area
              </label>
              <select
                value={focus}
                onChange={(e) => setFocus(e.target.value)}
                className="w-full p-3 bg-slate-800 border-2 border-white/20 rounded-xl text-white font-medium focus:border-blue-400 focus:outline-none"
              >
                <option value="general" className="bg-slate-800 text-white">General (Everything)</option>
                <option value="people" className="bg-slate-800 text-white">People Only</option>
                <option value="vehicles" className="bg-slate-800 text-white">Vehicles Only</option>
                <option value="objects" className="bg-slate-800 text-white">Objects Only</option>
              </select>
            </div>

            {/* Skip Idle */}
            <div>
              <label className="flex items-center gap-2 cursor-pointer mb-2">
                <input
                  type="checkbox"
                  checked={skipIdle}
                  onChange={(e) => setSkipIdle(e.target.checked)}
                  className="w-4 h-4"
                />
                <span className="text-base font-bold text-white">Skip idle periods</span>
              </label>
              <p className="text-sm text-blue-200 mt-2">Show only active events</p>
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
                Analyzing Surveillance Footage...
              </>
            ) : (
              <>
                <Video className="w-5 h-5" />
                Analyze Video
              </>
            )}
          </button>
        </div>
      )}

      {/* Results */}
      {result && (
        <div className="space-y-4">
          {/* Summary */}
          <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl p-8 shadow-2xl animate-slideUp">
            <h3 className="text-2xl font-bold text-white mb-6">Surveillance Summary</h3>
            
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
              <div className="bg-white/10 backdrop-blur-sm rounded-xl p-4">
                <p className="text-sm text-blue-200 mb-1">Total Events</p>
                <p className="text-3xl font-bold text-white">{result.summary.total_events}</p>
              </div>
              <div className="bg-blue-500/20 backdrop-blur-sm rounded-xl p-4">
                <p className="text-sm text-blue-200 mb-1">Activity</p>
                <p className="text-3xl font-bold text-white">{result.summary.activity_events}</p>
              </div>
              <div className="bg-red-500/20 backdrop-blur-sm rounded-xl p-4">
                <p className="text-sm text-red-200 mb-1">Alerts</p>
                <p className="text-3xl font-bold text-white">{result.summary.alert_events}</p>
              </div>
              <div className="bg-white/5 backdrop-blur-sm rounded-xl p-4">
                <p className="text-sm text-gray-200 mb-1">Idle</p>
                <p className="text-3xl font-bold text-white">{result.summary.idle_events}</p>
              </div>
            </div>

            <div className="flex gap-2 text-sm text-blue-200">
              <span className="bg-white/10 px-4 py-2 rounded-full font-bold">Interval: {result.interval_seconds}s</span>
              <span className="bg-white/10 px-4 py-2 rounded-full font-bold">Focus: {result.focus}</span>
            </div>
          </div>

          {/* Event Timeline */}
          <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl p-8 shadow-2xl animate-slideUp">
            <h3 className="text-2xl font-bold text-white mb-6 flex items-center gap-2">
              <Clock className="w-7 h-7 text-blue-300" />
              Event Timeline ({result.total_events} events)
            </h3>
            
            <div className="space-y-3 max-h-96 overflow-y-auto">
              {result.events.map((event, index) => (
                <div
                  key={index}
                  className={`border rounded-lg p-4 ${getCategoryColor(event.category)}`}
                >
                  <div className="flex items-start gap-3">
                    <span className="bg-white/10 text-white px-4 py-2 rounded-xl text-sm font-bold whitespace-nowrap backdrop-blur-sm">
                      {event.timestamp}
                    </span>
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        {getCategoryIcon(event.category)}
                        <span className="text-xs font-bold text-blue-200 uppercase">
                          {event.category}
                        </span>
                      </div>
                      <p className="text-white font-medium">{event.event}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Actions */}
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

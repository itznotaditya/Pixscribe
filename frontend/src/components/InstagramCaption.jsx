import { useState } from 'react'
import ImageUpload from './ImageUpload'
import { Loader2, Sparkles, Volume2, Copy, Check } from 'lucide-react'
import { generateCaption, describeImage, convertTextToSpeech } from '../services/api'

export default function InstagramCaption() {
  const [image, setImage] = useState(null)
  const [imagePreview, setImagePreview] = useState(null)
  const [loadingDescription, setLoadingDescription] = useState(false)
  const [loadingCaption, setLoadingCaption] = useState(false)
  const [description, setDescription] = useState('')
  const [selectedTone, setSelectedTone] = useState('')
  const [captions, setCaptions] = useState([])
  const [error, setError] = useState(null)
  const [copiedIndex, setCopiedIndex] = useState(null)
  const [playingAudio, setPlayingAudio] = useState(null)
  const [copiedDescription, setCopiedDescription] = useState(false)
  const [playingDescription, setPlayingDescription] = useState(false)
  
  const tones = [
    { value: 'funny', label: 'Funny', icon: '😄' },
    { value: 'poetic', label: 'Poetic', icon: '✨' },
    { value: 'dramatic', label: 'Dramatic', icon: '🎭' },
    { value: 'concise', label: 'Concise', icon: '📝' }
  ]

  const handleImageUpload = (file) => {
    if (!file) {
      // Reset everything when image is removed
      setImage(null)
      setImagePreview(null)
      setDescription('')
      setCaptions([])
      setSelectedTone('')
      setError(null)
      setEditingIndex(null)
      return
    }
    
    setImage(file)
    setError(null)
    setDescription('')
    setCaptions([])
    setSelectedTone('')
    
    const reader = new FileReader()
    reader.onload = (e) => setImagePreview(e.target.result)
    reader.readAsDataURL(file)
  }

  const handleGenerateDescription = async () => {
    if (!image) {
      setError('Please upload an image first')
      return
    }

    setLoadingDescription(true)
    setError(null)
    
    try {
      const reader = new FileReader()
      reader.onload = async (e) => {
        try {
          const base64Image = e.target.result
          const data = await describeImage({ image: base64Image })
          setDescription(data.description)
        } catch (err) {
          setError(err.message || 'Failed to generate description')
        } finally {
          setLoadingDescription(false)
        }
      }
      reader.readAsDataURL(image)
    } catch (err) {
      setError(err.message || 'Failed to generate description')
      setLoadingDescription(false)
    }
  }

  const handleGenerateCaption = async (tone) => {
    if (!image) {
      setError('Please upload an image first')
      return
    }

    setLoadingCaption(true)
    setError(null)
    setSelectedTone(tone)
    setCaptions([])
    
    try {
      const reader = new FileReader()
      reader.onload = async (e) => {
        try {
          const base64Image = e.target.result
          
          const data = await generateCaption({
            image: base64Image,
            tone: tone,
            add_hashtags: false,
            add_emojis: true,
            generate_all_tones: false
          })
          
          console.log('Caption generation response:', data)
          console.log('Captions array:', data.captions)
          
          if (data.captions && data.captions.length > 0) {
            setCaptions(data.captions)
          } else {
            throw new Error('No captions received from API')
          }
        } catch (err) {
          setError(err.message || 'Failed to generate caption')
        } finally {
          setLoadingCaption(false)
        }
      }
      reader.readAsDataURL(image)
    } catch (err) {
      setError(err.message || 'Failed to generate caption')
      setLoadingCaption(false)
    }
  }

  const handleCopyDescription = async () => {
    await navigator.clipboard.writeText(description)
    setCopiedDescription(true)
    setTimeout(() => setCopiedDescription(false), 2000)
  }

  const handleTTSDescription = async () => {
    try {
      setPlayingDescription(true)
      setError(null)
      
      const data = await convertTextToSpeech(description, {
        language: 'en',
        slow: false,
        remove_hashtags: true,
        remove_emojis: true
      })
      
      if (!data.audio_url) {
        throw new Error('No audio URL received')
      }
      
      const audioUrl = data.audio_url.startsWith('http') 
        ? data.audio_url 
        : `http://localhost:5000${data.audio_url}`
      
      const audio = new Audio(audioUrl)
      
      audio.onended = () => {
        setPlayingDescription(false)
      }
      
      audio.onerror = (e) => {
        console.error('Audio playback error:', e)
        setError('Failed to play audio - file may not exist')
        setPlayingDescription(false)
      }
      
      await audio.play()
    } catch (err) {
      console.error('TTS error:', err)
      setError(err.message || 'Failed to generate audio')
      setPlayingDescription(false)
    }
  }

  const handleCopy = async (caption, index) => {
    await navigator.clipboard.writeText(caption)
    setCopiedIndex(index)
    setTimeout(() => setCopiedIndex(null), 2000)
  }

  const handleTTS = async (caption, index) => {
    try {
      setPlayingAudio(index)
      setError(null)
      
      const data = await convertTextToSpeech(caption, {
        language: 'en',
        slow: false,
        remove_hashtags: true,
        remove_emojis: true
      })
      
      if (!data.audio_url) {
        throw new Error('No audio URL received')
      }
      
      const audioUrl = data.audio_url.startsWith('http') 
        ? data.audio_url 
        : `http://localhost:5000${data.audio_url}`
      
      const audio = new Audio(audioUrl)
      
      audio.onended = () => {
        setPlayingAudio(null)
      }
      
      audio.onerror = (e) => {
        console.error('Audio playback error:', e)
        setError('Failed to play audio - file may not exist')
        setPlayingAudio(null)
      }
      
      await audio.play()
    } catch (err) {
      console.error('TTS error:', err)
      setError(err.message || 'Failed to generate audio')
      setPlayingAudio(null)
    }
  }


  return (
    <div className="max-w-4xl mx-auto space-y-6 animate-fadeIn">
      {/* Image Upload */}
      <ImageUpload 
        onImageUpload={handleImageUpload}
        imagePreview={imagePreview}
      />

      {/* Generate Description Button */}
      {image && !description && !loadingDescription && (
        <div className="text-center animate-slideUp">
          <button
            onClick={handleGenerateDescription}
            disabled={loadingDescription}
            className="bg-gradient-to-r from-blue-600 to-blue-700 text-white px-10 py-4 rounded-xl font-bold hover:from-blue-700 hover:to-blue-800 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-3 mx-auto shadow-lg shadow-blue-500/50 hover:shadow-xl hover:shadow-blue-500/60 hover:scale-105 transform"
          >
            <Sparkles className="w-6 h-6" />
            Generate Description
          </button>
        </div>
      )}

      {/* Loading Card for Description */}
      {loadingDescription && (
        <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl p-10 text-center shadow-2xl animate-scaleIn">
          <Loader2 className="w-16 h-16 animate-spin mx-auto mb-6 text-blue-400" />
          <p className="text-white text-xl font-bold">Analyzing your image...</p>
          <p className="text-blue-200 text-sm mt-3">Generating descriptive caption</p>
          <div className="mt-6 h-2 w-48 mx-auto bg-white/10 rounded-full overflow-hidden">
            <div className="h-full bg-gradient-to-r from-blue-400 to-blue-600 rounded-full animate-shimmer" style={{width: '100%', backgroundSize: '200% 100%'}}></div>
          </div>
        </div>
      )}

      {/* Description Display */}
      {description && (
        <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl p-8 shadow-2xl animate-slideUp">
          <div className="flex items-start justify-between mb-4">
            <h3 className="text-xl font-bold text-white flex items-center gap-2">
              <Sparkles className="w-6 h-6 text-blue-300" />
              Descriptive Caption
            </h3>
            <div className="flex gap-2">
              <button
                onClick={handleTTSDescription}
                disabled={playingDescription}
                className="bg-gradient-to-r from-blue-500 to-blue-600 text-white px-4 py-2 rounded-xl text-sm font-bold hover:from-blue-600 hover:to-blue-700 transition-all duration-300 disabled:opacity-50 flex items-center gap-2 shadow-lg hover:shadow-xl hover:scale-105 transform"
              >
                <Volume2 className={`w-4 h-4 ${playingDescription ? 'animate-pulse' : ''}`} />
                {playingDescription ? 'Playing...' : 'Listen'}
              </button>
              <button
                onClick={handleCopyDescription}
                className="bg-white/10 text-white px-4 py-2 rounded-xl text-sm font-bold hover:bg-white/20 transition-all duration-300 flex items-center gap-2 shadow-lg hover:shadow-xl hover:scale-105 transform backdrop-blur-sm"
              >
                {copiedDescription ? (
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
          </div>
          <p className="text-white text-lg leading-relaxed whitespace-pre-wrap font-medium">{description}</p>
        </div>
      )}

      {/* Tone Selection */}
      {description && (
        <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl p-8 shadow-2xl animate-slideUp">
          <h3 className="text-2xl font-bold text-white mb-6">
            Select a Tone
          </h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {tones.map((tone) => (
              <button
                key={tone.value}
                onClick={() => handleGenerateCaption(tone.value)}
                disabled={loadingCaption}
                className={`relative px-6 py-4 rounded-xl font-bold transition-all duration-300 flex items-center justify-center gap-3 disabled:opacity-50 disabled:cursor-not-allowed transform hover:scale-105 shadow-lg ${
                  selectedTone === tone.value 
                    ? 'bg-gradient-to-r from-blue-500 to-blue-600 text-white shadow-blue-500/50' 
                    : 'bg-white/10 text-white hover:bg-white/20 backdrop-blur-sm'
                }`}
              >
                {loadingCaption && selectedTone === tone.value ? (
                  <div className="flex flex-col items-center">
                    <Loader2 className="w-6 h-6 animate-spin mb-1" />
                    <div className="text-xs">Loading...</div>
                  </div>
                ) : (
                  <>
                    <div className="text-2xl mb-1">{tone.icon}</div>
                    <div className="text-sm">{tone.label}</div>
                  </>
                )}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Loading Card */}
      {loadingCaption && (
        <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl p-12 text-center shadow-2xl animate-scaleIn">
          <Loader2 className="w-20 h-20 animate-spin mx-auto mb-6 text-blue-400" />
          <p className="text-white text-2xl font-bold">Generating {selectedTone} captions...</p>
          <p className="text-blue-200 text-base mt-3">Creating unique variations for you</p>
          <div className="mt-8 h-2 w-64 mx-auto bg-white/10 rounded-full overflow-hidden">
            <div className="h-full bg-gradient-to-r from-blue-400 via-blue-500 to-blue-600 rounded-full animate-shimmer" style={{width: '100%', backgroundSize: '200% 100%'}}></div>
          </div>
        </div>
      )}

      {captions.length > 0 && !loadingCaption && (
        <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-md border border-white/20 rounded-2xl p-8 shadow-2xl animate-slideUp">
          <div className="flex items-center gap-3 mb-6">
            <span className="text-4xl">{tones.find(t => t.value === selectedTone)?.icon}</span>
            <h3 className="text-2xl font-bold text-white">
              {tones.find(t => t.value === selectedTone)?.label} Captions
            </h3>
          </div>
          
          <div className="space-y-3">
            {captions.map((caption, index) => (
              <div key={index} className="bg-white/5 backdrop-blur-sm rounded-xl p-6 border border-white/10 hover:bg-white/10 hover:border-white/20 transition-all duration-300 hover:scale-[1.02] transform shadow-lg">
                <div className="flex items-start justify-between gap-3 mb-3">
                  <div className="flex-1">
                    <span className="text-blue-300 text-sm font-bold">Option {index + 1}</span>
                    <p className="text-white text-lg leading-relaxed mt-2 font-medium">
                      {caption || '(Empty caption - check console for errors)'}
                    </p>
                  </div>
                </div>
                
                <div className="flex gap-2 flex-wrap">
                  <button
                    onClick={() => handleCopy(caption, index)}
                    className="bg-gradient-to-r from-blue-500 to-blue-600 text-white px-4 py-2 rounded-lg text-sm font-bold hover:from-blue-600 hover:to-blue-700 transition-all duration-300 flex items-center gap-2 shadow-md hover:shadow-lg hover:scale-105 transform"
                    title="Copy caption"
                  >
                    {copiedIndex === index ? (
                      <><Check className="w-3 h-3" /> Copied!</>
                    ) : (
                      <><Copy className="w-3 h-3" /> Copy</>
                    )}
                  </button>
                  <button
                    onClick={() => handleTTS(caption, index)}
                    disabled={playingAudio === index}
                    className="bg-white/10 text-white px-4 py-2 rounded-lg text-sm font-bold hover:bg-white/20 transition-all duration-300 flex items-center gap-2 disabled:opacity-50 shadow-md hover:shadow-lg hover:scale-105 transform backdrop-blur-sm"
                    title="Text to speech"
                  >
                    <Volume2 className={`w-3 h-3 ${playingAudio === index ? 'animate-pulse' : ''}`} />
                    {playingAudio === index ? 'Playing...' : 'Listen'}
                  </button>
                </div>
              </div>
            ))}
          </div>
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

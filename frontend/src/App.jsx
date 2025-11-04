import { useState } from 'react'
import InstagramCaption from './components/InstagramCaption'
import VideoCaption from './components/VideoCaption'
import SurveillanceCaption from './components/SurveillanceCaption'
import MedicalCaption from './components/MedicalCaption'
import Header from './components/Header'
import TabNavigation from './components/TabNavigation'

function App() {
  const [activeTab, setActiveTab] = useState('instagram')

  const tabs = [
    { id: 'instagram', label: '📸 Instagram Captions', enabled: true },
    { id: 'video', label: '🎥 Video Captions', enabled: true },
    { id: 'surveillance', label: '📹 Surveillance', enabled: true },
    { id: 'medical', label: '🏥 Medical Reports', enabled: true },
  ]
  
  const additionalFeatures = []

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-800">
      <Header />
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        <TabNavigation 
          tabs={tabs} 
          activeTab={activeTab} 
          onTabChange={setActiveTab} 
        />
        
        <div className="mt-8 animate-fadeIn">
          <div style={{ display: activeTab === 'instagram' ? 'block' : 'none' }}>
            <InstagramCaption />
          </div>
          <div style={{ display: activeTab === 'video' ? 'block' : 'none' }}>
            <VideoCaption />
          </div>
          <div style={{ display: activeTab === 'surveillance' ? 'block' : 'none' }}>
            <SurveillanceCaption />
          </div>
          <div style={{ display: activeTab === 'medical' ? 'block' : 'none' }}>
            <MedicalCaption />
          </div>
        </div>
      </div>
    </div>
  )
}

function ComingSoon({ feature, phase }) {
  return (
    <div className="text-center py-20">
      <div className="text-6xl mb-4">🚧</div>
      <h2 className="text-2xl font-semibold text-gray-700 mb-2">{feature}</h2>
      <p className="text-gray-500">Coming in Phase {phase}</p>
    </div>
  )
}

export default App

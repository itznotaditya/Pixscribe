export default function TabNavigation({ tabs, activeTab, onTabChange }) {
  return (
    <div className="bg-white/5 backdrop-blur-md rounded-2xl p-2 border border-white/10 shadow-2xl">
      <nav className="grid grid-cols-2 md:grid-cols-4 gap-2">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => tab.enabled && onTabChange(tab.id)}
            disabled={!tab.enabled}
            className={`
              relative px-6 py-4 font-bold whitespace-nowrap rounded-xl transition-all duration-300 transform
              ${activeTab === tab.id 
                ? 'bg-gradient-to-r from-blue-500 to-blue-600 text-white shadow-lg shadow-blue-500/50 scale-105' 
                : tab.enabled 
                  ? 'text-blue-100 hover:bg-white/10 hover:scale-105' 
                  : 'text-gray-500 cursor-not-allowed opacity-50'
              }
            `}
          >
            <span className="relative z-10">{tab.label}</span>
            {activeTab === tab.id && (
              <div className="absolute inset-0 bg-gradient-to-r from-blue-400 to-blue-600 rounded-xl blur opacity-50 animate-pulse"></div>
            )}
          </button>
        ))}
      </nav>
    </div>
  )
}

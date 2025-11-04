export default function Header() {
  return (
    <header className="bg-gradient-to-r from-blue-950 via-slate-900 to-blue-950 shadow-2xl border-b border-blue-800/30 backdrop-blur-sm">
      <div className="container mx-auto px-4 py-10 max-w-7xl">
        <div className="text-center">
          <div className="inline-block animate-slideDown">
            <h1 className="text-5xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-blue-200 via-white to-blue-200 mb-3 tracking-tight flex items-center justify-center gap-2">
              <span>✨</span>
              <span>Pixscribe</span>
            </h1>
            <div className="h-1 w-32 mx-auto bg-gradient-to-r from-transparent via-blue-400 to-transparent rounded-full animate-pulse"></div>
          </div>
          <p className="text-blue-200/70 text-sm mt-4 font-medium tracking-wide">The Universal Vision-to-Text Engine</p>
        </div>
      </div>
    </header>
  )
}

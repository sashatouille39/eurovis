import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { Sparkles, Trophy, Play, History, Home } from 'lucide-react';
import './App.css';
import HomePage from './components/HomePage';
import CareerMode from './components/CareerMode';
import SandboxMode from './components/SandboxMode';
import HistoryPage from './components/HistoryPage';

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gradient-to-br from-eurovision-blue via-purple-900 to-eurovision-purple">
        {/* Header */}
        <header className="bg-black bg-opacity-50 backdrop-blur-md border-b-4 border-eurovision-gold shadow-lg">
          <div className="container mx-auto px-4 py-4">
            <div className="flex items-center justify-between">
              <Link to="/" className="flex items-center space-x-3 hover:scale-105 transition-transform">
                <Sparkles className="w-10 h-10 text-eurovision-gold animate-pulse" />
                <h1 className="text-3xl font-bold text-white shimmer bg-clip-text text-transparent">
                  Eurovision Simulator
                </h1>
              </Link>
              
              <nav className="flex space-x-4">
                <NavLink to="/" icon={<Home className="w-5 h-5" />} text="Accueil" />
                <NavLink to="/career" icon={<Play className="w-5 h-5" />} text="Carrière" />
                <NavLink to="/sandbox" icon={<Trophy className="w-5 h-5" />} text="Bac à Sable" />
                <NavLink to="/history" icon={<History className="w-5 h-5" />} text="Historique" />
              </nav>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="container mx-auto px-4 py-8">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/career" element={<CareerMode />} />
            <Route path="/sandbox" element={<SandboxMode />} />
            <Route path="/history" element={<HistoryPage />} />
          </Routes>
        </main>

        {/* Footer */}
        <footer className="bg-black bg-opacity-50 backdrop-blur-md border-t-4 border-eurovision-gold mt-16 py-6">
          <div className="container mx-auto px-4 text-center text-white">
            <p className="text-sm">🎵 Eurovision Simulator 2025 - Créez votre propre spectacle! 🎵</p>
          </div>
        </footer>
      </div>
    </Router>
  );
}

function NavLink({ to, icon, text }) {
  return (
    <Link
      to={to}
      className="flex items-center space-x-2 px-4 py-2 rounded-lg bg-eurovision-gold bg-opacity-20 hover:bg-opacity-40 text-white font-semibold transition-all hover:scale-105 border-2 border-transparent hover:border-eurovision-gold"
      data-testid={`nav-${text.toLowerCase()}`}
    >
      {icon}
      <span>{text}</span>
    </Link>
  );
}

export default App;

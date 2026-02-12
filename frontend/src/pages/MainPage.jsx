import { useState, useEffect, useCallback } from "react";
import { useAuth, API } from "../App";
import axios from "axios";
import { toast } from "sonner";
import { 
  Fish, LogOut, Trophy, Gift, Clock, Star, 
  ChevronRight, Sparkles, RefreshCw, X 
} from "lucide-react";

// Components
import Aquarium from "../components/Aquarium";
import FishInfoPanel from "../components/FishInfoPanel";
import CaseOpener from "../components/CaseOpener";
import Leaderboard from "../components/Leaderboard";

const MainPage = () => {
  const { user, token, logout, updateUser } = useAuth();
  const [selectedFish, setSelectedFish] = useState(null);
  const [aquariumFish, setAquariumFish] = useState([]);
  const [leaderboard, setLeaderboard] = useState([]);
  const [spinStatus, setSpinStatus] = useState(null);
  const [nextRefresh, setNextRefresh] = useState(null);
  const [isSpinning, setIsSpinning] = useState(false);
  const [lastWin, setLastWin] = useState(null);
  const [loading, setLoading] = useState(true);

  const headers = { Authorization: `Bearer ${token}` };

  // Fetch initial data
  const fetchData = useCallback(async () => {
    try {
      const [aquariumRes, leaderboardRes, statusRes] = await Promise.all([
        axios.get(`${API}/aquarium`),
        axios.get(`${API}/leaderboard`),
        axios.get(`${API}/case/status`, { headers })
      ]);

      setAquariumFish(aquariumRes.data.fish);
      setNextRefresh(new Date(aquariumRes.data.next_refresh));
      setLeaderboard(leaderboardRes.data);
      setSpinStatus(statusRes.data);
    } catch (error) {
      console.error("Failed to fetch data:", error);
      toast.error("Ошибка загрузки данных");
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    fetchData();
    
    // Refresh leaderboard every 30 seconds
    const interval = setInterval(() => {
      axios.get(`${API}/leaderboard`).then(res => setLeaderboard(res.data));
    }, 30000);

    return () => clearInterval(interval);
  }, [fetchData]);

  // Handle fish click
  const handleFishClick = async (fish) => {
    try {
      const response = await axios.get(`${API}/fish/${fish.fish_id}`);
      setSelectedFish(response.data);
    } catch (error) {
      console.error("Failed to get fish details:", error);
    }
  };

  // Handle case open
  const handleCaseOpen = async (result) => {
    setLastWin(result);
    updateUser({ 
      points: result.total_points,
      fish_collected: [...(user.fish_collected || []), result.fish.id]
    });
    
    // Refresh leaderboard
    const leaderboardRes = await axios.get(`${API}/leaderboard`);
    setLeaderboard(leaderboardRes.data);
    
    // Update spin status
    setSpinStatus(prev => ({
      ...prev,
      spins_available: result.spins_remaining
    }));
  };

  // Refresh aquarium manually
  const refreshAquarium = async () => {
    try {
      const response = await axios.get(`${API}/aquarium`);
      setAquariumFish(response.data.fish);
      setNextRefresh(new Date(response.data.next_refresh));
      toast.success("Аквариум обновлён!");
    } catch (error) {
      toast.error("Не удалось обновить");
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="flex flex-col items-center gap-4">
          <div className="w-16 h-16 border-4 border-cyan-500 border-t-transparent rounded-full animate-spin" />
          <p className="text-slate-400 text-lg">Загрузка океана...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen relative">
      {/* Header */}
      <header className="sticky top-0 z-50 glass border-b border-white/10">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center">
              <Fish className="w-5 h-5 text-white" />
            </div>
            <h1 className="text-xl font-bold text-white hidden sm:block">OceanPoints</h1>
          </div>

          <div className="flex items-center gap-4">
            {/* Points */}
            <div className="flex items-center gap-2 bg-slate-800/50 px-4 py-2 rounded-full">
              <Star className="w-5 h-5 text-yellow-400" />
              <span data-testid="user-points" className="font-bold text-white">{user?.points || 0}</span>
            </div>

            {/* Spins */}
            <div className="flex items-center gap-2 bg-slate-800/50 px-4 py-2 rounded-full">
              <Gift className="w-5 h-5 text-cyan-400" />
              <span data-testid="user-spins" className="font-bold text-white">{spinStatus?.spins_available || 0}</span>
            </div>

            {/* User */}
            <div className="flex items-center gap-3">
              <span className="text-slate-300 hidden md:block">{user?.username}</span>
              <button
                data-testid="logout-btn"
                onClick={logout}
                className="p-2 hover:bg-slate-800 rounded-lg transition-colors"
                title="Выйти"
              >
                <LogOut className="w-5 h-5 text-slate-400" />
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-6 space-y-8">
        {/* Aquarium Section */}
        <section className="relative">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-2xl font-bold text-white flex items-center gap-2">
              <Fish className="w-6 h-6 text-cyan-400" />
              Аквариум
            </h2>
            <div className="flex items-center gap-4">
              {nextRefresh && (
                <div className="flex items-center gap-2 text-slate-400 text-sm">
                  <Clock className="w-4 h-4" />
                  <span>Обновление: {nextRefresh.toLocaleTimeString()}</span>
                </div>
              )}
              <button
                data-testid="refresh-aquarium-btn"
                onClick={refreshAquarium}
                className="p-2 hover:bg-slate-800 rounded-lg transition-colors"
                title="Обновить"
              >
                <RefreshCw className="w-5 h-5 text-slate-400" />
              </button>
            </div>
          </div>

          <Aquarium 
            fish={aquariumFish} 
            onFishClick={handleFishClick}
          />
        </section>

        {/* Case Opener Section */}
        <section>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-2xl font-bold text-white flex items-center gap-2">
              <Gift className="w-6 h-6 text-cyan-400" />
              Открыть кейс
            </h2>
            <div className="flex items-center gap-2 text-slate-400">
              <Sparkles className="w-4 h-4" />
              <span>{spinStatus?.spins_available || 0} прокруток доступно</span>
            </div>
          </div>

          <CaseOpener
            token={token}
            spinsAvailable={spinStatus?.spins_available || 0}
            onResult={handleCaseOpen}
            isSpinning={isSpinning}
            setIsSpinning={setIsSpinning}
          />

          {/* Hours until reset */}
          {spinStatus && spinStatus.spins_available === 0 && (
            <p className="text-center text-slate-400 mt-4">
              <Clock className="w-4 h-4 inline mr-2" />
              До сброса: {Math.floor(spinStatus.hours_until_reset)} ч {Math.round((spinStatus.hours_until_reset % 1) * 60)} мин
            </p>
          )}
        </section>

        {/* Leaderboard Section */}
        <section>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-2xl font-bold text-white flex items-center gap-2">
              <Trophy className="w-6 h-6 text-yellow-400" />
              Таблица лидеров
            </h2>
          </div>

          <Leaderboard data={leaderboard} currentUser={user?.username} />
        </section>
      </main>

      {/* Fish Info Panel */}
      {selectedFish && (
        <FishInfoPanel 
          fish={selectedFish} 
          onClose={() => setSelectedFish(null)}
        />
      )}

      {/* Win Modal */}
      {lastWin && !isSpinning && (
        <div 
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 animate-fade-in"
          onClick={() => setLastWin(null)}
        >
          <div 
            className="glass rounded-3xl p-8 max-w-md mx-4 text-center animate-fade-in"
            onClick={e => e.stopPropagation()}
            style={{ borderColor: lastWin.fish.color }}
          >
            <button
              data-testid="close-win-modal"
              onClick={() => setLastWin(null)}
              className="absolute top-4 right-4 p-2 hover:bg-white/10 rounded-lg"
            >
              <X className="w-5 h-5" />
            </button>

            <div 
              className="w-32 h-32 mx-auto mb-4 rounded-full flex items-center justify-center"
              style={{ 
                background: `radial-gradient(circle, ${lastWin.fish.color}30, transparent)`,
                boxShadow: `0 0 40px ${lastWin.fish.color}40`
              }}
            >
              <img 
                src={lastWin.fish.image} 
                alt={lastWin.fish.name}
                className="w-24 h-24 object-cover rounded-full"
              />
            </div>

            <h3 className="text-2xl font-bold mb-2" style={{ color: lastWin.fish.color }}>
              {lastWin.fish.name}
            </h3>
            
            <div 
              className="inline-block px-4 py-1 rounded-full text-sm font-semibold mb-4"
              style={{ 
                backgroundColor: `${lastWin.fish.color}20`,
                color: lastWin.fish.color
              }}
            >
              {lastWin.fish.rarity.toUpperCase()}
            </div>

            <div className="space-y-2">
              <p className="text-2xl font-bold text-yellow-400">
                +{lastWin.points_earned} очков
              </p>
              {lastWin.is_new && (
                <p className="text-cyan-400 flex items-center justify-center gap-2">
                  <Sparkles className="w-5 h-5" />
                  Новая рыбка в коллекции!
                </p>
              )}
            </div>

            <button
              data-testid="close-win-btn"
              onClick={() => setLastWin(null)}
              className="btn-primary mt-6"
            >
              Отлично!
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default MainPage;

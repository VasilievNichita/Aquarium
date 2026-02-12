import { useState, useRef, useEffect } from "react";
import { API } from "../App";
import axios from "axios";
import { toast } from "sonner";
import { Gift, Play, Loader2 } from "lucide-react";

const CaseOpener = ({ token, spinsAvailable, onResult, isSpinning, setIsSpinning }) => {
  const [reel, setReel] = useState([]);
  const [winner, setWinner] = useState(null);
  const [reelOffset, setReelOffset] = useState(0);
  const reelRef = useRef(null);
  const ITEM_WIDTH = 128; // 120px item + 8px gap

  // Generate reel items for display
  const generateDisplayReel = async () => {
    try {
      const response = await axios.get(`${API}/case/reel`);
      return response.data.reel;
    } catch (error) {
      console.error("Failed to generate reel:", error);
      return [];
    }
  };

  // Initialize reel
  useEffect(() => {
    const initReel = async () => {
      const initialReel = await generateDisplayReel();
      setReel(initialReel);
    };
    initReel();
  }, []);

  const handleSpin = async () => {
    if (spinsAvailable <= 0 || isSpinning) {
      toast.error("Нет доступных прокруток!");
      return;
    }

    setIsSpinning(true);
    setWinner(null);
    setReelOffset(0);

    try {
      // Get the actual result from server
      const resultResponse = await axios.post(`${API}/case/open`, {}, {
        headers: { Authorization: `Bearer ${token}` }
      });
      const result = resultResponse.data;

      // Generate new reel with winner placed at specific position
      const newReel = await generateDisplayReel();
      
      // Place winner at position 15 (center after spin)
      const winnerIndex = 15;
      newReel[winnerIndex] = {
        id: result.fish.id,
        name: result.fish.name,
        rarity: result.fish.rarity,
        image: result.fish.image,
        color: result.fish.color
      };
      
      setReel(newReel);

      // Calculate final offset to center winner
      // We want item at index 15 to be in center
      // Container is ~full width, visible area shows ~5-6 items
      // Center position = container width / 2 - item width / 2
      const finalOffset = (winnerIndex * ITEM_WIDTH) - (window.innerWidth / 2) + (ITEM_WIDTH / 2);
      
      // Start animation after reel is set
      requestAnimationFrame(() => {
        // Random variance for natural feel
        const variance = (Math.random() - 0.5) * 20;
        setReelOffset(finalOffset + variance);
      });

      // Wait for animation to complete
      setTimeout(() => {
        setWinner(result);
        setIsSpinning(false);
        onResult(result);
      }, 4500);

    } catch (error) {
      console.error("Spin failed:", error);
      const message = error.response?.data?.detail || "Ошибка при открытии кейса";
      toast.error(message);
      setIsSpinning(false);
    }
  };

  return (
    <div data-testid="case-opener" className="glass rounded-3xl p-6 overflow-hidden">
      {/* Reel Container */}
      <div className="relative h-48 mb-6 overflow-hidden rounded-2xl bg-black/30 border-y-2 border-yellow-500/30">
        {/* Center indicator */}
        <div className="absolute left-1/2 top-0 bottom-0 w-[2px] bg-yellow-400 z-20 -translate-x-1/2" />
        <div className="absolute left-1/2 top-0 w-0 h-0 z-20 -translate-x-1/2 border-l-[10px] border-r-[10px] border-t-[15px] border-l-transparent border-r-transparent border-t-yellow-400" />
        <div className="absolute left-1/2 bottom-0 w-0 h-0 z-20 -translate-x-1/2 border-l-[10px] border-r-[10px] border-b-[15px] border-l-transparent border-r-transparent border-b-yellow-400" />

        {/* Gradient overlays */}
        <div className="absolute left-0 top-0 bottom-0 w-32 bg-gradient-to-r from-black/80 to-transparent z-10 pointer-events-none" />
        <div className="absolute right-0 top-0 bottom-0 w-32 bg-gradient-to-l from-black/80 to-transparent z-10 pointer-events-none" />

        {/* Reel */}
        <div 
          ref={reelRef}
          className="case-reel absolute top-1/2 -translate-y-1/2 left-0 flex items-center gap-2 px-4"
          style={{
            transform: `translateY(-50%) translateX(-${reelOffset}px)`,
            transition: isSpinning ? 'transform 4s cubic-bezier(0.25, 1, 0.5, 1)' : 'none'
          }}
        >
          {reel.map((item, index) => (
            <div
              key={`${item.id}-${index}`}
              data-testid={`reel-item-${index}`}
              className={`case-item flex-shrink-0 w-[120px] h-[140px] rounded-xl flex flex-col items-center justify-center gap-2 transition-all ${
                winner && winner.fish.id === item.id && index === 15 ? 'winner ring-4 ring-yellow-400' : ''
              }`}
              style={{ 
                borderColor: item.color,
                boxShadow: `0 0 15px ${item.color}30`
              }}
            >
              <div 
                className="w-16 h-16 rounded-full overflow-hidden"
                style={{ boxShadow: `0 0 20px ${item.color}50` }}
              >
                <img 
                  src={item.image} 
                  alt={item.name}
                  className="w-full h-full object-cover"
                />
              </div>
              <span 
                className="text-xs font-semibold text-center px-2 truncate w-full"
                style={{ color: item.color }}
              >
                {item.name}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Spin Button */}
      <div className="flex flex-col items-center gap-4">
        <button
          data-testid="spin-btn"
          onClick={handleSpin}
          disabled={spinsAvailable <= 0 || isSpinning}
          className={`
            relative px-12 py-4 rounded-full font-bold text-lg
            flex items-center gap-3 transition-all duration-300
            ${spinsAvailable > 0 && !isSpinning
              ? 'bg-gradient-to-r from-yellow-500 to-orange-500 hover:from-yellow-400 hover:to-orange-400 text-black shadow-lg shadow-yellow-500/30 hover:shadow-yellow-500/50 hover:scale-105'
              : 'bg-slate-700 text-slate-400 cursor-not-allowed'
            }
          `}
        >
          {isSpinning ? (
            <>
              <Loader2 className="w-6 h-6 animate-spin" />
              Крутим...
            </>
          ) : (
            <>
              <Play className="w-6 h-6" />
              Крутить кейс
            </>
          )}
        </button>

        {/* Spins remaining */}
        <p className="text-slate-400 flex items-center gap-2">
          <Gift className="w-5 h-5 text-cyan-400" />
          Осталось прокруток: <span className="font-bold text-white">{spinsAvailable}</span>
        </p>
      </div>

      {/* Rarity Legend */}
      <div className="mt-6 flex flex-wrap justify-center gap-3">
        {[
          { name: 'Обычная', color: '#06b6d4', chance: '40%' },
          { name: 'Необычная', color: '#22c55e', chance: '30%' },
          { name: 'Редкая', color: '#a855f7', chance: '20%' },
          { name: 'Эпическая', color: '#f97316', chance: '7%' },
          { name: 'Легендарная', color: '#eab308', chance: '2.5%' },
          { name: 'Мифическая', color: '#f43f5e', chance: '0.5%' }
        ].map(r => (
          <div 
            key={r.name}
            className="flex items-center gap-2 text-xs px-3 py-1 rounded-full"
            style={{ 
              backgroundColor: `${r.color}20`,
              color: r.color
            }}
          >
            <span className="w-2 h-2 rounded-full" style={{ backgroundColor: r.color }} />
            {r.name} ({r.chance})
          </div>
        ))}
      </div>
    </div>
  );
};

export default CaseOpener;

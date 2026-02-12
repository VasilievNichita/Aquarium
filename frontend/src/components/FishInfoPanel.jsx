import { X, Star, Sparkles, Info, History } from "lucide-react";

const RARITY_LABELS = {
  common: "Обычная",
  uncommon: "Необычная",
  rare: "Редкая",
  epic: "Эпическая",
  legendary: "Легендарная",
  mythical: "Мифическая"
};

const FishInfoPanel = ({ fish, onClose }) => {
  if (!fish) return null;

  return (
    <>
      {/* Backdrop */}
      <div 
        className="fixed inset-0 bg-black/50 z-40 lg:bg-transparent"
        onClick={onClose}
      />
      
      {/* Panel */}
      <div 
        data-testid="fish-info-panel"
        className="fixed left-0 top-0 bottom-0 w-full sm:w-96 z-50 glass border-r border-white/10 overflow-y-auto animate-slide-in"
      >
        {/* Close button */}
        <button
          data-testid="close-fish-panel"
          onClick={onClose}
          className="absolute top-4 right-4 p-2 hover:bg-white/10 rounded-lg transition-colors z-10"
        >
          <X className="w-6 h-6 text-slate-400" />
        </button>

        {/* Fish image */}
        <div 
          className="relative h-64 overflow-hidden"
          style={{
            background: `linear-gradient(180deg, ${fish.color}20 0%, transparent 100%)`
          }}
        >
          <img 
            src={fish.image} 
            alt={fish.name}
            className="w-full h-full object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-[#0f172a] to-transparent" />
          
          {/* Rarity badge */}
          <div 
            className="absolute bottom-4 left-4 px-4 py-2 rounded-full font-bold text-sm flex items-center gap-2"
            style={{ 
              backgroundColor: `${fish.color}30`,
              color: fish.color,
              boxShadow: `0 0 20px ${fish.color}40`
            }}
          >
            <Sparkles className="w-4 h-4" />
            {RARITY_LABELS[fish.rarity] || fish.rarity}
          </div>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6">
          {/* Name & Points */}
          <div>
            <h2 className="text-3xl font-bold text-white mb-1">{fish.name}</h2>
            <p className="text-slate-400 text-sm">{fish.name_en}</p>
            
            <div className="flex items-center gap-2 mt-3">
              <Star className="w-5 h-5 text-yellow-400" />
              <span className="text-xl font-bold text-yellow-400">{fish.points}</span>
              <span className="text-slate-400">очков</span>
            </div>
          </div>

          {/* Description */}
          <div className="glass rounded-2xl p-4">
            <div className="flex items-center gap-2 text-cyan-400 mb-3">
              <Info className="w-5 h-5" />
              <h3 className="font-semibold">Описание</h3>
            </div>
            <p className="text-slate-300 leading-relaxed">{fish.description}</p>
          </div>

          {/* History */}
          <div className="glass rounded-2xl p-4">
            <div className="flex items-center gap-2 text-purple-400 mb-3">
              <History className="w-5 h-5" />
              <h3 className="font-semibold">История</h3>
            </div>
            <p className="text-slate-300 leading-relaxed">{fish.history}</p>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-2 gap-4">
            <div className="glass rounded-xl p-4 text-center">
              <p className="text-slate-400 text-sm mb-1">Редкость</p>
              <p 
                className="font-bold text-lg"
                style={{ color: fish.color }}
              >
                {RARITY_LABELS[fish.rarity]}
              </p>
            </div>
            <div className="glass rounded-xl p-4 text-center">
              <p className="text-slate-400 text-sm mb-1">Очки</p>
              <p className="font-bold text-lg text-yellow-400">{fish.points}</p>
            </div>
          </div>

          {/* Rarity visual */}
          <div className="glass rounded-xl p-4">
            <p className="text-slate-400 text-sm mb-3">Шкала редкости</p>
            <div className="flex gap-1">
              {['common', 'uncommon', 'rare', 'epic', 'legendary', 'mythical'].map((r, i) => {
                const colors = {
                  common: '#06b6d4',
                  uncommon: '#22c55e',
                  rare: '#a855f7',
                  epic: '#f97316',
                  legendary: '#eab308',
                  mythical: '#f43f5e'
                };
                const isActive = ['common', 'uncommon', 'rare', 'epic', 'legendary', 'mythical'].indexOf(fish.rarity) >= i;
                
                return (
                  <div 
                    key={r}
                    className="flex-1 h-2 rounded-full transition-all"
                    style={{ 
                      backgroundColor: isActive ? colors[r] : '#1e293b',
                      boxShadow: isActive ? `0 0 10px ${colors[r]}60` : 'none'
                    }}
                  />
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </>
  );
};

export default FishInfoPanel;

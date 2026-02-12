import { Trophy, Fish, Star, Crown, Medal } from "lucide-react";
import { ScrollArea } from "./ui/scroll-area";

const Leaderboard = ({ data, currentUser }) => {
  const getRankIcon = (rank) => {
    switch (rank) {
      case 1:
        return <Crown className="w-5 h-5 text-yellow-400" />;
      case 2:
        return <Medal className="w-5 h-5 text-slate-300" />;
      case 3:
        return <Medal className="w-5 h-5 text-orange-400" />;
      default:
        return <span className="w-5 h-5 flex items-center justify-center text-slate-400">{rank}</span>;
    }
  };

  const getRankClass = (rank) => {
    switch (rank) {
      case 1:
        return "rank-1 bg-yellow-500/10 border-yellow-500/30";
      case 2:
        return "rank-2 bg-slate-400/10 border-slate-400/30";
      case 3:
        return "rank-3 bg-orange-500/10 border-orange-500/30";
      default:
        return "border-transparent hover:border-white/10";
    }
  };

  if (!data || data.length === 0) {
    return (
      <div data-testid="leaderboard-empty" className="glass rounded-2xl p-8 text-center">
        <Trophy className="w-12 h-12 text-slate-600 mx-auto mb-4" />
        <p className="text-slate-400">Таблица лидеров пуста</p>
        <p className="text-slate-500 text-sm mt-2">Будь первым, кто откроет кейс!</p>
      </div>
    );
  }

  return (
    <div data-testid="leaderboard" className="glass rounded-2xl overflow-hidden">
      {/* Header */}
      <div className="grid grid-cols-12 gap-4 px-6 py-4 bg-slate-800/50 border-b border-white/10 text-sm font-semibold text-slate-400">
        <div className="col-span-1 text-center">#</div>
        <div className="col-span-4 sm:col-span-3">Игрок</div>
        <div className="col-span-3 sm:col-span-2 text-center flex items-center justify-center gap-1">
          <Star className="w-4 h-4" /> Очки
        </div>
        <div className="col-span-2 text-center flex items-center justify-center gap-1">
          <Fish className="w-4 h-4" /> Рыбки
        </div>
        <div className="col-span-2 sm:col-span-4 hidden sm:block">Редчайшая</div>
      </div>

      {/* Body */}
      <ScrollArea className="h-[400px]">
        <div className="divide-y divide-white/5">
          {data.map((entry) => {
            const isCurrentUser = entry.username === currentUser;
            
            return (
              <div
                key={entry.rank}
                data-testid={`leaderboard-row-${entry.rank}`}
                className={`
                  grid grid-cols-12 gap-4 px-6 py-4 items-center transition-all
                  leaderboard-row border-l-2
                  ${getRankClass(entry.rank)}
                  ${isCurrentUser ? 'bg-cyan-500/10 border-l-cyan-500' : ''}
                `}
              >
                {/* Rank */}
                <div className="col-span-1 flex justify-center">
                  {getRankIcon(entry.rank)}
                </div>

                {/* Username */}
                <div className="col-span-4 sm:col-span-3">
                  <span className={`font-semibold ${isCurrentUser ? 'text-cyan-400' : 'text-white'}`}>
                    {entry.username}
                    {isCurrentUser && <span className="ml-2 text-xs text-cyan-400">(вы)</span>}
                  </span>
                </div>

                {/* Points */}
                <div className="col-span-3 sm:col-span-2 text-center">
                  <span className={`font-bold ${entry.rank <= 3 ? 'text-yellow-400' : 'text-white'}`}>
                    {entry.points.toLocaleString()}
                  </span>
                </div>

                {/* Fish count */}
                <div className="col-span-2 text-center">
                  <span className="text-cyan-400 font-semibold">{entry.fish_count}</span>
                </div>

                {/* Rarest fish */}
                <div className="col-span-2 sm:col-span-4 hidden sm:block">
                  {entry.rarest_fish ? (
                    <span className="text-purple-400 text-sm truncate block">
                      {entry.rarest_fish}
                    </span>
                  ) : (
                    <span className="text-slate-500 text-sm">—</span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </ScrollArea>

      {/* Footer */}
      <div className="px-6 py-3 bg-slate-800/30 border-t border-white/10 text-center">
        <p className="text-slate-500 text-sm">
          Обновляется автоматически при открытии кейсов
        </p>
      </div>
    </div>
  );
};

export default Leaderboard;

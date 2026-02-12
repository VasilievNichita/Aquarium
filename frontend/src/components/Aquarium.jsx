import { useState, useEffect, useRef } from "react";

const Aquarium = ({ fish, onFishClick }) => {
  const containerRef = useRef(null);
  const [fishPositions, setFishPositions] = useState({});

  // Initialize fish positions
  useEffect(() => {
    const positions = {};
    fish.forEach(f => {
      positions[f.id] = {
        x: f.position_x,
        y: f.position_y,
        direction: f.direction,
        speed: f.speed
      };
    });
    setFishPositions(positions);
  }, [fish]);

  // Animate fish
  useEffect(() => {
    const interval = setInterval(() => {
      setFishPositions(prev => {
        const newPositions = { ...prev };
        
        Object.keys(newPositions).forEach(id => {
          const pos = newPositions[id];
          const fishData = fish.find(f => f.id === id);
          if (!fishData) return;

          // Move fish
          let newX = pos.x + (pos.direction * pos.speed * 0.05);
          
          // Bounce off edges
          if (newX < -5) {
            newX = -5;
            pos.direction = 1;
          } else if (newX > 95) {
            newX = 95;
            pos.direction = -1;
          }

          // Slight vertical wobble
          const wobble = Math.sin(Date.now() / 1000 + parseInt(id.split('_')[1], 16)) * 2;

          newPositions[id] = {
            ...pos,
            x: newX,
            yOffset: wobble
          };
        });

        return newPositions;
      });
    }, 50);

    return () => clearInterval(interval);
  }, [fish]);

  // Generate bubbles
  const bubbles = [...Array(20)].map((_, i) => ({
    id: i,
    size: Math.random() * 15 + 5,
    left: Math.random() * 100,
    delay: Math.random() * 10,
    duration: Math.random() * 5 + 8
  }));

  return (
    <div 
      ref={containerRef}
      data-testid="aquarium-container"
      className="aquarium-container relative h-[50vh] min-h-[400px] w-full rounded-3xl overflow-hidden border border-white/10 shadow-2xl shadow-cyan-900/20"
      style={{
        background: `
          linear-gradient(180deg, rgba(2,6,23,0.3) 0%, rgba(2,6,23,0.7) 100%),
          url('https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=1920&q=80')
        `,
        backgroundSize: 'cover',
        backgroundPosition: 'center'
      }}
    >
      {/* Water overlay */}
      <div className="absolute inset-0 bg-gradient-to-b from-cyan-900/20 to-blue-900/40 pointer-events-none" />
      
      {/* Caustic light effect */}
      <div 
        className="absolute inset-0 opacity-30 pointer-events-none"
        style={{
          background: 'radial-gradient(ellipse at 50% 0%, rgba(6,182,212,0.3) 0%, transparent 50%)'
        }}
      />

      {/* Bubbles */}
      {bubbles.map(bubble => (
        <div
          key={bubble.id}
          className="bubble"
          style={{
            width: bubble.size,
            height: bubble.size,
            left: `${bubble.left}%`,
            bottom: '-20px',
            animationDelay: `${bubble.delay}s`,
            animationDuration: `${bubble.duration}s`
          }}
        />
      ))}

      {/* Fish */}
      {fish.map(f => {
        const pos = fishPositions[f.id] || { x: f.position_x, y: f.position_y, direction: f.direction };
        const yPos = f.position_y + (pos.yOffset || 0);
        
        return (
          <div
            key={f.id}
            data-testid={`fish-${f.id}`}
            onClick={() => onFishClick(f)}
            className="fish cursor-pointer transition-all duration-300 hover:scale-125"
            style={{
              left: `${pos.x}%`,
              top: `${yPos}%`,
              transform: `scaleX(${pos.direction}) scale(${f.size})`,
              color: f.color,
              zIndex: Math.floor(yPos)
            }}
          >
            <div 
              className="relative w-16 h-16 rounded-full overflow-hidden"
              style={{
                boxShadow: `0 0 20px ${f.color}60, 0 0 40px ${f.color}30`,
                animation: 'pulse-glow 3s ease-in-out infinite'
              }}
            >
              <img 
                src={f.image} 
                alt={f.name}
                className="w-full h-full object-cover"
                loading="lazy"
              />
              {/* Rarity indicator */}
              <div 
                className="absolute bottom-0 left-0 right-0 h-1"
                style={{ backgroundColor: f.color }}
              />
            </div>
            
            {/* Name tooltip on hover */}
            <div 
              className="absolute -bottom-6 left-1/2 -translate-x-1/2 whitespace-nowrap text-xs font-semibold px-2 py-1 rounded-full opacity-0 group-hover:opacity-100 transition-opacity"
              style={{ 
                backgroundColor: `${f.color}30`,
                color: f.color
              }}
            >
              {f.name}
            </div>
          </div>
        );
      })}

      {/* Bottom gradient overlay */}
      <div className="absolute bottom-0 left-0 right-0 h-24 bg-gradient-to-t from-[#020617] to-transparent pointer-events-none" />

      {/* Decorative seaweed */}
      <div className="absolute bottom-0 left-[10%] w-8 h-32 opacity-30">
        <div className="w-full h-full bg-gradient-to-t from-green-600 to-transparent rounded-full" 
          style={{ animation: 'float 4s ease-in-out infinite' }} 
        />
      </div>
      <div className="absolute bottom-0 left-[25%] w-6 h-24 opacity-20">
        <div className="w-full h-full bg-gradient-to-t from-green-700 to-transparent rounded-full"
          style={{ animation: 'float 5s ease-in-out infinite', animationDelay: '1s' }}
        />
      </div>
      <div className="absolute bottom-0 right-[15%] w-10 h-36 opacity-25">
        <div className="w-full h-full bg-gradient-to-t from-green-600 to-transparent rounded-full"
          style={{ animation: 'float 4.5s ease-in-out infinite', animationDelay: '0.5s' }}
        />
      </div>
    </div>
  );
};

export default Aquarium;

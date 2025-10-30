import { LucideIcon } from 'lucide-react';

interface StatCardProps {
  title: string;
  value: string | number;
  change?: number;
  icon: LucideIcon;
  iconColor: string;
  iconBgColor: string;
}

const StatCard = ({ title, value, change, icon: Icon, iconColor, iconBgColor }: StatCardProps) => {
  const isPositive = change && change > 0;
  const isNegative = change && change < 0;

  return (
    <div className="card-glow p-6 group hover:scale-105 transition-all duration-300 relative overflow-hidden">
      {/* Animated gradient overlay */}
      <div className="absolute inset-0 bg-gradient-to-br from-neon-600/5 via-transparent to-cyber-600/5 opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
      
      <div className="relative flex items-start justify-between">
        <div className="flex-1 space-y-3">
          <p className="text-sm font-medium text-gray-400 tracking-wide uppercase">
            {title}
          </p>
          <p className="text-4xl font-bold text-gray-100 tabular-nums">
            {value}
          </p>
          {change !== undefined && (
            <div className="flex items-center space-x-2">
              <span
                className={`text-sm font-semibold px-2 py-1 rounded-lg ${
                  isPositive 
                    ? 'text-neon-400 bg-neon-950/30' 
                    : isNegative 
                    ? 'text-red-400 bg-red-950/30' 
                    : 'text-gray-400 bg-dark-100'
                }`}
              >
                {isPositive ? '↑' : isNegative ? '↓' : '→'} {Math.abs(change)}%
              </span>
              <span className="text-xs text-gray-500 font-mono">vs last week</span>
            </div>
          )}
        </div>
        
        {/* Icon with glow effect */}
        <div className={`relative ${iconBgColor} p-4 rounded-2xl group-hover:scale-110 group-hover:rotate-6 transition-all duration-300 shadow-cyber`}>
          <Icon className={`w-7 h-7 ${iconColor}`} />
          <div className="absolute inset-0 bg-gradient-to-br from-neon-400/20 to-transparent rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
        </div>
      </div>
      
      {/* Bottom glow line */}
      <div className="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-transparent via-neon-500/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
    </div>
  );
};

export default StatCard;

import { Sparkles, Lightbulb, TrendingUp, Target } from 'lucide-react';
import { AIInsight } from '../types';

interface AIInsightCardProps {
  insight: AIInsight;
}

const AIInsightCard = ({ insight }: AIInsightCardProps) => {
  const getIcon = () => {
    switch (insight.type) {
      case 'suggestion':
      case 'tip':
        return <Lightbulb className="w-5 h-5" />;
      case 'achievement':
      case 'success':
        return <Target className="w-5 h-5" />;
      case 'improvement':
      case 'info':
        return <TrendingUp className="w-5 h-5" />;
      case 'warning':
        return <Sparkles className="w-5 h-5" />;
      default:
        return <Sparkles className="w-5 h-5" />;
    }
  };

  const getStyles = () => {
    switch (insight.type) {
      case 'achievement':
      case 'success':
        return {
          border: 'border-neon-800/30',
          iconBg: 'bg-neon-950/50',
          iconColor: 'text-neon-400',
          glowColor: 'from-neon-600/10',
        };
      case 'suggestion':
      case 'tip':
        return {
          border: 'border-cyber-800/30',
          iconBg: 'bg-cyber-950/50',
          iconColor: 'text-cyber-400',
          glowColor: 'from-cyber-600/10',
        };
      case 'improvement':
      case 'info':
        return {
          border: 'border-emerald-800/30',
          iconBg: 'bg-emerald-950/50',
          iconColor: 'text-emerald-400',
          glowColor: 'from-emerald-600/10',
        };
      case 'warning':
        return {
          border: 'border-amber-800/30',
          iconBg: 'bg-amber-950/50',
          iconColor: 'text-amber-400',
          glowColor: 'from-amber-600/10',
        };
      default:
        return {
          border: 'border-neon-900/30',
          iconBg: 'bg-dark-100/50',
          iconColor: 'text-neon-400',
          glowColor: 'from-neon-600/10',
        };
    }
  };

  const styles = getStyles();
  const displayDate = insight.timestamp || insight.date || new Date().toISOString();
  const displayMessage = insight.message || insight.description || '';

  return (
    <div className={`card-glow group relative overflow-hidden`}>
      {/* Gradient overlay */}
      <div className={`absolute inset-0 bg-gradient-to-br ${styles.glowColor} via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500`} />
      
      <div className="relative p-5">
        <div className="flex items-start space-x-4">
          {/* Icon */}
          <div className={`${styles.iconBg} p-3 rounded-xl flex-shrink-0 group-hover:scale-110 transition-transform duration-300 shadow-cyber`}>
            <div className={styles.iconColor}>
              {getIcon()}
            </div>
          </div>
          
          {/* Content */}
          <div className="flex-1 min-w-0 space-y-2">
            <div className="flex items-start justify-between gap-2">
              <h4 className={`font-semibold text-gray-100 text-base group-hover:${styles.iconColor} transition-colors`}>
                {insight.title}
              </h4>
              <span className="text-xs text-gray-500 font-mono whitespace-nowrap bg-dark-100/50 px-2 py-1 rounded">
                {new Date(displayDate).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
              </span>
            </div>
            <p className="text-sm text-gray-400 leading-relaxed">
              {displayMessage}
            </p>
          </div>
        </div>
      </div>
      
      {/* Bottom indicator */}
      <div className={`absolute bottom-0 left-0 right-0 h-0.5 bg-gradient-to-r ${styles.glowColor} via-transparent to-transparent opacity-50 group-hover:opacity-100 transition-opacity`} />
    </div>
  );
};

export default AIInsightCard;

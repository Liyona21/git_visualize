const LoadingSpinner = () => {
  return (
    <div className="flex items-center justify-center p-12">
      <div className="relative">
        {/* Outer ring */}
        <div className="w-20 h-20 border-4 border-neon-900/30 border-t-neon-500 rounded-full animate-spin shadow-neon"></div>
        {/* Middle ring */}
        <div className="absolute inset-2 flex items-center justify-center">
          <div className="w-12 h-12 border-4 border-cyber-900/30 border-t-cyber-500 rounded-full animate-spin shadow-cyber" style={{ animationDirection: 'reverse', animationDuration: '1s' }}></div>
        </div>
        {/* Inner glow */}
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="w-4 h-4 bg-neon-500 rounded-full animate-pulse shadow-neon-lg"></div>
        </div>
      </div>
    </div>
  );
};

export default LoadingSpinner;

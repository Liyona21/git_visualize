import { XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from 'recharts';
import { CommitActivity } from '../types';

interface ActivityChartProps {
  data: CommitActivity[];
}

const ActivityChart = ({ data }: ActivityChartProps) => {
  // Data is already formatted from backend, just use it directly
  console.log('📊 ActivityChart received data:', data);

  return (
    <div className="card-glow relative overflow-hidden group">
      {/* Animated background */}
      <div className="absolute inset-0 bg-gradient-to-br from-neon-500/5 via-transparent to-cyber-500/5 opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
      
      <div className="relative p-6">
        <div className="mb-6">
          <div className="flex items-center space-x-2 mb-2">
            <div className="w-1.5 h-6 bg-gradient-to-b from-neon-500 to-cyber-500 rounded-full" />
            <h3 className="text-lg font-semibold text-white">Commit Activity</h3>
          </div>
          <p className="text-sm text-gray-400">Your commits over the last 30 days</p>
        </div>
        
        <ResponsiveContainer width="100%" height={300}>
          <AreaChart data={data}>
            <defs>
              <linearGradient id="colorCommits" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#22c55e" stopOpacity={0.4}/>
                <stop offset="95%" stopColor="#22c55e" stopOpacity={0.05}/>
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" opacity={0.3} />
            <XAxis 
              dataKey="date" 
              stroke="#6b7280"
              style={{ fontSize: '11px', fill: '#9ca3af' }}
              tick={{ fill: '#9ca3af' }}
            />
            <YAxis 
              stroke="#6b7280"
              style={{ fontSize: '11px', fill: '#9ca3af' }}
              tick={{ fill: '#9ca3af' }}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: '#18181b',
                border: '1px solid rgba(34, 197, 94, 0.3)',
                borderRadius: '12px',
                color: '#fff',
                boxShadow: '0 0 20px rgba(34, 197, 94, 0.2)',
              }}
              itemStyle={{ color: '#22c55e' }}
              labelStyle={{ color: '#9ca3af', fontWeight: 'bold', marginBottom: '8px' }}
            />
            <Area
              type="monotone"
              dataKey="commits"
              stroke="#22c55e"
              strokeWidth={2}
              fillOpacity={1}
              fill="url(#colorCommits)"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
      
      {/* Bottom glow indicator */}
      <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-gradient-to-r from-transparent via-neon-500/50 to-transparent opacity-50 group-hover:opacity-100 transition-opacity" />
    </div>
  );
};

export default ActivityChart;

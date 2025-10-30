import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';

interface CodeChangesChartProps {
  data: Array<{
    date: string;
    additions: number;
    deletions: number;
  }>;
}

const CodeChangesChart = ({ data }: CodeChangesChartProps) => {
  // Data is already formatted from backend, just use it directly
  console.log('📊 CodeChangesChart received data:', data);
  
  // Check if we have any meaningful data
  const hasData = data.some(item => item.additions > 0 || item.deletions > 0);

  return (
    <div className="card-glow relative overflow-hidden group">
      {/* Animated background */}
      <div className="absolute inset-0 bg-gradient-to-br from-neon-500/5 via-transparent to-cyber-500/5 opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
      
      <div className="relative p-6">
        <div className="mb-6">
          <div className="flex items-center space-x-2 mb-2">
            <div className="w-1.5 h-6 bg-gradient-to-b from-neon-500 to-cyber-500 rounded-full" />
            <h3 className="text-lg font-semibold text-white">Code Changes</h3>
          </div>
          <p className="text-sm text-gray-400">Lines added and deleted over time</p>
          {!hasData && (
            <p className="text-xs text-amber-500 mt-2 flex items-center space-x-1">
              <span>⚠️</span>
              <span>Line change data not available from GitHub API</span>
            </p>
          )}
        </div>
        
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={data}>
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
              itemStyle={{ color: '#fff' }}
              labelStyle={{ color: '#22c55e', fontWeight: 'bold', marginBottom: '8px' }}
            />
            <Legend 
              wrapperStyle={{ color: '#9ca3af', fontSize: '12px' }}
              iconType="circle"
            />
            <Bar 
              dataKey="additions" 
              fill="#22c55e" 
              radius={[6, 6, 0, 0]}
              name="Additions"
            />
            <Bar 
              dataKey="deletions" 
              fill="#ef4444" 
              radius={[6, 6, 0, 0]}
              name="Deletions"
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
      
      {/* Bottom glow indicator */}
      <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-gradient-to-r from-transparent via-neon-500/50 to-transparent opacity-50 group-hover:opacity-100 transition-opacity" />
    </div>
  );
};

export default CodeChangesChart;

import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';

interface PRStatusChartProps {
  data: {
    name: string;
    value: number;
    color: string;
  }[];
}

const PRStatusChart = ({ data }: PRStatusChartProps) => {
  const COLORS = ['#22c55e', '#10b981', '#6b7280'];
  
  return (
    <div className="card-glow relative overflow-hidden group h-full">
      {/* Animated background */}
      <div className="absolute inset-0 bg-gradient-to-br from-neon-500/5 via-transparent to-cyber-500/5 opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
      
      <div className="relative p-6">
        <div className="mb-6">
          <div className="flex items-center space-x-2 mb-2">
            <div className="w-1.5 h-6 bg-gradient-to-b from-neon-500 to-cyber-500 rounded-full" />
            <h3 className="text-lg font-semibold text-white">Pull Request Status</h3>
          </div>
          <p className="text-sm text-gray-400">Distribution of your PRs</p>
        </div>
        
        <ResponsiveContainer width="100%" height={250}>
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              labelLine={false}
              outerRadius={80}
              fill="#8884d8"
              dataKey="value"
            >
              {data.map((_entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                backgroundColor: '#18181b',
                border: '1px solid rgba(34, 197, 94, 0.3)',
                borderRadius: '12px',
                color: '#fff',
                boxShadow: '0 0 20px rgba(34, 197, 94, 0.2)',
              }}
              itemStyle={{ color: '#fff' }}
            />
          </PieChart>
        </ResponsiveContainer>

        <div className="mt-6 grid grid-cols-2 gap-4">
          {data.map((item, index) => (
            <div key={index} className="flex items-center space-x-2">
              <div
                className="w-3 h-3 rounded-full shadow-neon"
                style={{ backgroundColor: COLORS[index % COLORS.length] }}
              />
              <div>
                <p className="text-sm font-medium text-gray-100">{item.value}</p>
                <p className="text-xs text-gray-500">{item.name}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
      
      {/* Bottom glow indicator */}
      <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-gradient-to-r from-transparent via-cyber-500/50 to-transparent opacity-50 group-hover:opacity-100 transition-opacity" />
    </div>
  );
};

export default PRStatusChart;

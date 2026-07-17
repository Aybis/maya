import { motion } from 'framer-motion'
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { FiTrendingUp } from 'react-icons/fi'

interface DataPoint {
  name: string
  value: number
  value2?: number
}

interface AnalyticsChartProps {
  title: string
  data: DataPoint[]
  dataKey1: string
  dataKey2?: string
  type?: 'bar' | 'line'
  color1?: string
  color2?: string
}

const AnalyticsChart = ({
  title,
  data,
  dataKey1,
  dataKey2,
  type = 'bar',
  color1 = '#3b82f6',
  color2 = '#8b5cf6',
}: AnalyticsChartProps) => {
  const ChartComponent = type === 'bar' ? BarChart : LineChart
  const DataComponent = type === 'bar' ? Bar : Line

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="bg-white rounded-lg shadow-lg p-6"
    >
      <div className="flex items-center gap-2 mb-6">
        <FiTrendingUp className="text-blue-600" size={20} />
        <h3 className="text-lg font-bold text-gray-900">{title}</h3>
      </div>

      <ResponsiveContainer width="100%" height={300}>
        <ChartComponent data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
          <XAxis dataKey="name" stroke="#6b7280" />
          <YAxis stroke="#6b7280" />
          <Tooltip
            contentStyle={{
              backgroundColor: '#1f2937',
              border: 'none',
              borderRadius: '8px',
              color: '#fff',
            }}
          />
          <Legend />
          <DataComponent dataKey={dataKey1} fill={color1} name={dataKey1} />
          {dataKey2 && <DataComponent dataKey={dataKey2} fill={color2} name={dataKey2} />}
        </ChartComponent>
      </ResponsiveContainer>
    </motion.div>
  )
}

export default AnalyticsChart

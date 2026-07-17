import { motion } from 'framer-motion'
import { FiMessageSquare, FiSettings, FiBarChart3, FiLogOut } from 'react-icons/fi'

interface AnimatedHeaderProps {
  username: string
  onLogout: () => void
}

const AnimatedHeader = ({ username, onLogout }: AnimatedHeaderProps) => {
  return (
    <motion.div
      initial={{ y: -50, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.5 }}
      className="bg-gradient-to-r from-blue-600 to-purple-600 text-white p-6 shadow-lg"
    >
      <div className="flex items-center justify-between max-w-7xl mx-auto">
        <motion.div
          initial={{ x: -20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="flex items-center gap-3"
        >
          <div className="text-3xl">🤖</div>
          <div>
            <h1 className="text-2xl font-bold">Maya</h1>
            <p className="text-sm text-blue-100">AI Chat with RAG</p>
          </div>
        </motion.div>

        <motion.div
          initial={{ x: 20, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="flex items-center gap-4"
        >
          <div className="text-right hidden sm:block">
            <p className="font-semibold">{username}</p>
            <p className="text-sm text-blue-100">Active</p>
          </div>
          <motion.button
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            onClick={onLogout}
            className="p-2 hover:bg-white/20 rounded-lg transition"
            title="Logout"
          >
            <FiLogOut size={20} />
          </motion.button>
        </motion.div>
      </div>
    </motion.div>
  )
}

export default AnimatedHeader

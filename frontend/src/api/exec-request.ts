import axios from 'axios'
import { message } from '../utils/naive-api'

const execRequest = axios.create({
  baseURL: 'http://localhost:8010', // 修正：指向 FastAPI exec-engine 的宿主机映射端口
  timeout: 10000
})

execRequest.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res.code === 200) {
      return res.data
    }
    return res
  },
  (error) => {
    message.error('执行引擎连接失败')
    return Promise.reject(error)
  }
)

export default execRequest

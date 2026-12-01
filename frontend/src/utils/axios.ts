/* eslint-disable indent */

import URLConfig from '../../config'
import axios from 'axios'

const instance = axios.create({
    baseURL: URLConfig.APP_API_URL,
    withCredentials: true,
    headers: {
        Accept: 'application/json'
        // Authorization: `Bearer ${bearer}`
    }
})

export function Axios (context) {
    const bearer = typeof context === 'object' ? context.state.bearer : context

    return instance.interceptors.request.use((config) => {
        // axios 1.x: headers are flat (no headers.common)
        config.headers.Authorization = `Bearer ${bearer}`
        return config
    })
}

export default instance

import { GlobalThemeOverrides } from 'naive-ui'

export const aiSenseTheme: GlobalThemeOverrides = {
  common: {
    primaryColor: '#0077ff',
    primaryColorHover: '#3399ff',
    primaryColorPressed: '#0055cc',
    primaryColorSuppl: '#3399ff',
    bodyColor: '#f0f7ff',
    cardColor: '#ffffff',
    modalColor: '#ffffff',
    popoverColor: '#ffffff',
    textColor1: '#1a1f36',
    textColor2: '#4f5b76',
    textColor3: '#697386',
    borderColor: '#d1e1ff',
  },
  Card: {
    borderRadius: '16px',
    borderColor: '#e1eeff',
    titleTextColor: '#1a1f36',
  },
  Layout: {
    siderColor: '#ffffff',
    headerColor: '#ffffff',
    color: '#f0f7ff',
  },
  Menu: {
    itemTextColor: '#4f5b76',
    itemIconColor: '#4f5b76',
    itemTextColorHover: '#0077ff',
    itemIconColorHover: '#0077ff',
    itemTextColorActive: '#0077ff',
    itemIconColorActive: '#0077ff',
    itemColorActive: 'rgba(0, 119, 255, 0.1)',
    itemColorActiveHover: 'rgba(0, 119, 255, 0.15)',
  }
}

// 玻璃拟态样式（浅色版）
export const glassStyle = {
  backdropFilter: 'blur(10px)',
  backgroundColor: 'rgba(255, 255, 255, 0.7)',
  border: '1px solid rgba(255, 255, 255, 0.5)',
  boxShadow: '0 8px 32px 0 rgba(31, 38, 135, 0.07)'
}

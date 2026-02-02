import { createDiscreteApi, darkTheme } from 'naive-ui'
import { aiSenseTheme } from '../theme/theme'

const { message, notification, dialog, loadingBar } = createDiscreteApi(
  ['message', 'notification', 'dialog', 'loadingBar'],
  {
    configProviderProps: {
      theme: darkTheme,
      themeOverrides: aiSenseTheme
    }
  }
)

export { message, notification, dialog, loadingBar }

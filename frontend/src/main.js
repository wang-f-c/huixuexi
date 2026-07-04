import { createApp } from 'vue'
import { createPinia } from 'pinia'
import {
  MagicStick, Guide, Flag, Collection, Clock, Loading,
  ZoomIn, ZoomOut, FullScreen, Download, Refresh, Upload,
  Search, Document, Delete, View, VideoPlay, InfoFilled,
  UserFilled, User, Monitor, ChatDotRound, DataAnalysis,
  FolderOpened, Setting, Plus, Close, Paperclip, Microphone,
  Position, CopyDocument, ArrowLeft, Cpu, Menu, RefreshRight,
  SwitchButton, Lock, Brush, Sunny, Moon
} from '@element-plus/icons-vue'

import App from './App.vue'
import router from './router'
import './styles/index.scss'

const icons = {
  MagicStick, Guide, Flag, Collection, Clock, Loading,
  ZoomIn, ZoomOut, FullScreen, Download, Refresh, Upload,
  Search, Document, Delete, View, VideoPlay, InfoFilled,
  UserFilled, User, Monitor, ChatDotRound, DataAnalysis,
  FolderOpened, Setting, Plus, Close, Paperclip, Microphone,
  Position, CopyDocument, ArrowLeft, Cpu, Menu, RefreshRight,
  SwitchButton, Lock, Brush, Sunny, Moon
}

const app = createApp(App)

// 全局错误处理器：捕获未处理的 Vue 错误
app.config.errorHandler = (err, instance, info) => {
  console.error('[Vue Error]', info, err)
}

for (const [key, component] of Object.entries(icons)) {
  app.component(key, component)
}

app.use(createPinia())
app.use(router)

app.mount('#app')

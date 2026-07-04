import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import AutoImport from 'unplugin-auto-import/vite'
import Components from 'unplugin-vue-components/vite'
import path from 'path'

function kebabCase(str) {
  return str.replace(/([A-Z])/g, '-$1').toLowerCase().slice(1)
}

const SUB_COMPONENT_MAP = {
  'ElMenuItem': 'menu',
  'ElMenuItemGroup': 'menu',
  'ElSubMenu': 'menu',
  'ElTabPane': 'tabs',
  'ElFormItem': 'form',
  'ElTableColumn': 'table',
  'ElOption': 'select',
  'ElOptionGroup': 'select',
  'ElButtonGroup': 'button',
  'ElRow': 'row',
  'ElCol': 'col',
  'ElAvatarGroup': 'avatar',
  'ElBadge': 'badge',
  'ElCard': 'card',
  'ElInfiniteScroll': 'infinite-scroll',
  'ElLoading': 'loading',
  'ElCarouselItem': 'carousel',
  'ElCollapseItem': 'collapse',
  'ElBreadcrumbItem': 'breadcrumb',
  'ElStep': 'steps',
  'ElTimelineItem': 'timeline',
  'ElDescriptionsItem': 'descriptions',
  'ElDropdownItem': 'dropdown',
  'ElDropdownMenu': 'dropdown',
  'ElSkeletonItem': 'skeleton',
  'ElCheckTag': 'check-tag',
  'ElInputNumber': 'input-number',
  'ElInputTag': 'input-tag',
  'ElRadioButton': 'radio',
  'ElRadioGroup': 'radio',
  'ElCheckboxButton': 'checkbox',
  'ElCheckboxGroup': 'checkbox',
  'ElCascaderPanel': 'cascader',
  'ElSelectV2': 'select-v2',
  'ElTableV2': 'table-v2',
  'ElTreeSelect': 'tree-select',
  'ElTreeV2': 'tree-v2',
  'ElImage': 'image',
  'ElImageViewer': 'image',
  'ElCountdown': 'countdown',
  'ElSegmented': 'segmented',
  'ElText': 'text',
  'ElSplitterPanel': 'splitter',
  'ElWatermark': 'watermark',
  'ElTourStep': 'tour',
  'ElAnchorLink': 'anchor',
  'ElPageHeader': 'page-header',
  'ElResult': 'result',
  'ElSpace': 'space',
  'ElStatistic': 'statistic',
  'ElMention': 'mention',
  'ElLink': 'link',
  'ElDivider': 'divider',
  'ElEmpty': 'empty',
  'ElProgress': 'progress',
  'ElSwitch': 'switch',
  'ElSlider': 'slider',
  'ElRate': 'rate',
  'ElUpload': 'upload',
  'ElTag': 'tag',
  'ElPagination': 'pagination',
  'ElScrollbar': 'scrollbar',
  'ElConfigProvider': 'config-provider',
  'ElOverlay': 'overlay',
}

function resolveComponentPath(name) {
  if (SUB_COMPONENT_MAP[name]) {
    return `element-plus/es/components/${SUB_COMPONENT_MAP[name]}/index.mjs`
  }
  const partialName = kebabCase(name.slice(2))
  return `element-plus/es/components/${partialName}/index.mjs`
}

function resolveStylePath(name) {
  let dirName
  if (SUB_COMPONENT_MAP[name]) {
    dirName = SUB_COMPONENT_MAP[name]
  } else {
    dirName = kebabCase(name.slice(2))
  }
  return [
    `element-plus/es/components/base/style/css`,
    `element-plus/es/components/${dirName}/style/css`
  ]
}

function ElementPlusOnDemandResolver() {
  return {
    type: 'component',
    resolve(name) {
      if (!/^El[A-Z]/.test(name)) return
      if (/^ElIcon.+/.test(name)) {
        return {
          name: name.replace(/^ElIcon/, ''),
          from: '@element-plus/icons-vue'
        }
      }
      return {
        name,
        from: resolveComponentPath(name),
        sideEffects: resolveStylePath(name)
      }
    }
  }
}

function ElementPlusApiResolver() {
  return {
    type: 'api',
    resolve(name) {
      if (!/^El(Message|MessageBox|Notification|Loading)$/.test(name)) return
      return {
        name,
        from: resolveComponentPath(name),
        sideEffects: resolveStylePath(name)
      }
    }
  }
}

export default defineConfig({
  plugins: [
    vue(),
    AutoImport({
      resolvers: [ElementPlusApiResolver()],
      dts: 'src/auto-imports.d.ts'
    }),
    Components({
      resolvers: [ElementPlusOnDemandResolver()],
      dts: 'src/components.d.ts'
    })
  ],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src')
    }
  },
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes('markmap-lib') || id.includes('markmap-view')) {
            return 'markmap'
          }
          if (id.includes('element-plus') && !id.includes('icons-vue')) {
            return 'element-plus'
          }
          if (id.includes('@element-plus/icons-vue')) {
            return 'element-icons'
          }
          if (id.includes('@vue-flow')) {
            return 'vue-flow'
          }
          if (id.includes('@dagrejs/dagre')) {
            return 'dagre'
          }
          if (id.includes('echarts') || id.includes('zrender')) {
            return 'echarts'
          }
          if (id.includes('node_modules/vue/') || id.includes('node_modules/@vue/') || id.includes('node_modules/vue-dom/')) {
            return 'vue-vendor'
          }
          if (id.includes('node_modules/axios/')) {
            return 'axios'
          }
          if (id.includes('node_modules/marked/') || id.includes('node_modules/acorn')) {
            return 'marked'
          }
          if (id.includes('node_modules/pinia/')) {
            return 'pinia'
          }
          if (id.includes('node_modules/vue-router/')) {
            return 'vue-router'
          }
          if (id.includes('node_modules/dompurify/')) {
            return 'dompurify'
          }
          if (id.includes('node_modules/highlight.js/')) {
            return 'highlightjs'
          }
          if (id.includes('html2canvas') || id.includes('jspdf')) {
            return 'pdf-export'
          }
          if (id.includes('node_modules')) {
            return 'vendor'
          }
        }
      }
    }
  },
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/output': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  },
  css: {
    preprocessorOptions: {
      scss: {
        additionalData: `@use "@/styles/variables.scss" as *; @use "@/styles/mixins.scss" as *;`
      }
    }
  },
  test: {
    environment: 'jsdom',
    globals: true,
    css: false,
    deps: {
      optimizer: {
        web: {
          include: ['element-plus']
        }
      }
    }
  }
})

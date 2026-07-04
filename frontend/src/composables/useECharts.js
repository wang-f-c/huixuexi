import { ref, onUnmounted, shallowRef } from 'vue'
import * as echarts from 'echarts/core'
import { RadarChart, LineChart, BarChart, PieChart } from 'echarts/charts'
import { TooltipComponent, LegendComponent, RadarComponent, GridComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

echarts.use([
  RadarChart, LineChart, BarChart, PieChart,
  TooltipComponent, LegendComponent, RadarComponent, GridComponent,
  CanvasRenderer
])

export function useECharts(chartRef) {
  const chartInstance = shallowRef(null)
  let resizeHandler = null

  const initChart = async (option) => {
    if (!chartRef?.value) return

    if (chartInstance.value) {
      chartInstance.value.dispose()
    }

    chartInstance.value = echarts.init(chartRef.value)
    chartInstance.value.setOption(option)
  }

  const resize = () => {
    chartInstance.value?.resize()
  }

  resizeHandler = () => {
    chartInstance.value?.resize()
  }
  window.addEventListener('resize', resizeHandler)

  onUnmounted(() => {
    if (chartInstance.value) {
      chartInstance.value.dispose()
      chartInstance.value = null
    }
    if (resizeHandler) {
      window.removeEventListener('resize', resizeHandler)
    }
  })

  return { initChart, chartInstance, resize }
}

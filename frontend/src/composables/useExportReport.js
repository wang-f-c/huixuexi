import html2canvas from 'html2canvas'
import { jsPDF } from 'jspdf'

export function useExportReport() {
  const exportToPDF = async (elementId, filename = '学习评估报告') => {
    const el = document.getElementById(elementId)
    if (!el) {
      ElMessage.error('导出内容未找到')
      return
    }

    const loadingMsg = ElMessage({
      message: '正在生成PDF报告...',
      type: 'info',
      duration: 0
    })

    try {
      const canvas = await html2canvas(el, {
        scale: 2,
        useCORS: true,
        backgroundColor: '#ffffff',
        logging: false
      })

      const imgData = canvas.toDataURL('image/jpeg', 0.95)
      const imgWidth = 190
      const pageHeight = 277
      const imgHeight = (canvas.height * imgWidth) / canvas.width

      const pdf = new jsPDF('p', 'mm', 'a4')
      let heightLeft = imgHeight
      let position = 10

      pdf.addImage(imgData, 'JPEG', 10, position, imgWidth, imgHeight)
      heightLeft -= pageHeight

      while (heightLeft > 0) {
        position = heightLeft - imgHeight + 10
        pdf.addPage()
        pdf.addImage(imgData, 'JPEG', 10, position, imgWidth, imgHeight)
        heightLeft -= pageHeight
      }

      pdf.save(`${filename}.pdf`)
      ElMessage.success('PDF报告导出成功')
    } catch (e) {
      console.error('PDF导出失败:', e)
      ElMessage.error('PDF导出失败')
    } finally {
      loadingMsg.close()
    }
  }

  const exportChartImage = (chartInstance, filename = '图表') => {
    if (!chartInstance) {
      ElMessage.error('图表实例未找到')
      return
    }
    const url = chartInstance.getDataURL({
      type: 'png',
      pixelRatio: 2,
      backgroundColor: '#fff'
    })
    const a = document.createElement('a')
    a.href = url
    a.download = `${filename}.png`
    a.click()
    ElMessage.success('图表导出成功')
  }

  return { exportToPDF, exportChartImage }
}

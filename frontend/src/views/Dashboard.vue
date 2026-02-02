<template>
  <div class="dashboard">
    <n-grid :x-gap="12" :y-gap="12" :cols="4">
      <n-gi v-for="stat in stats" :key="stat.title">
        <n-card :bordered="false" :style="glassStyle">
          <n-statistic :label="stat.title" :value="stat.value">
            <template #prefix>
              <n-icon :component="stat.icon" color="#00D1FF" />
            </template>
          </n-statistic>
        </n-card>
      </n-gi>
    </n-grid>

    <n-card title="AI 任务执行看板" :bordered="false" style="margin-top: 24px;" :style="glassStyle">
      <div id="chart" style="height: 400px;"></div>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { NGrid, NGi, NCard, NStatistic, NIcon } from 'naive-ui'
import * as echarts from 'echarts'
import { glassStyle } from '../theme/theme'
import { CheckCircleOutlined, CloseCircleOutlined, HourglassOutlined, RobotOutlined } from '@vicons/antd'

const stats = [
  { title: '总接口数', value: 128, icon: RobotOutlined },
  { title: '执行成功率', value: '98.5%', icon: CheckCircleOutlined },
  { title: 'AI 修复建议', value: 42, icon: HourglassOutlined },
  { title: '待处理任务', value: 3, icon: CloseCircleOutlined }
]

onMounted(() => {
  const chartDom = document.getElementById('chart')!
  const myChart = echarts.init(chartDom) // 移除 'dark'
  myChart.setOption({
    title: { text: '本周任务执行趋势', left: 'center', textStyle: { color: '#0077ff' } },
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis' },
    xAxis: { 
      type: 'category', 
      data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
      axisLine: { lineStyle: { color: '#4f5b76' } }
    },
    yAxis: { 
      type: 'value',
      splitLine: { lineStyle: { type: 'dashed', color: '#e1eeff' } }
    },
    series: [{
      data: [120, 200, 150, 80, 70, 110, 130],
      type: 'line',
      smooth: true,
      color: '#0077ff',
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(0, 119, 255, 0.2)' },
          { offset: 1, color: 'transparent' }
        ])
      }
    }]
  })
})
</script>

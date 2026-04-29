import React, { createContext, useContext, useState, useEffect, useCallback } from 'react'

const translations = {
  en: {
    brand: 'DL2 Analytics',
    newChat: 'New Chat',
    noConversations: 'No conversations yet',
    today: 'Today',
    yesterday: 'Yesterday',
    thisWeek: 'This Week',
    older: 'Older',
    theme: 'Theme',
    dark: 'Dark',
    light: 'Light',
    lang: 'Lang',
    dataSchema: 'Data Schema',
    loading: 'Loading...',
    rename: 'Rename',
    delete: 'Delete',
    deleteConfirm: 'Delete this conversation? This cannot be undone.',
    cancel: 'Cancel',
    deleteBtn: 'Delete',
    collapse: 'Collapse sidebar',
    thinking: 'Thinking',
    sqlQuery: 'SQL Query',
    copy: 'Copy',
    copied: '✓ Copied',
    collapse_code: 'Collapse',
    showAllLines: 'Show all {n} lines',
    results: 'Results',
    row: 'row',
    rows: 'rows',
    chart: 'Chart',
    fullscreen: 'Fullscreen',
    chartView: 'Chart View',
    followUp: 'Follow-up Questions',
    retry: 'Retry',
    inputPlaceholder: 'Ask anything about DL2 data...',
    sampleTitle: 'DL2 Analytics Agent',
    sampleSubtitle: 'Ask questions about Dying Light 2 player data',
    sampleQ1: 'What questions may I ask?',
    sampleQ2: 'What is the daily active user count by platform for the last 30 days?',
    sampleQ3: 'Show me the monthly pay rate and ARPPU across all platforms',
    status1: 'Analyzing your question...',
    status2: 'Querying BigQuery...',
    status3: 'Crunching the numbers...',
    status4: 'Building the response...',
    status5: 'Almost there...',
    fun1: 'Crunching numbers at the speed of light...',
    fun2: 'Asking BigQuery nicely...',
    fun3: 'Counting all the zombies...',
    fun4: 'Bribing the database with cookies...',
    fun5: 'Teaching SQL to a parrot...',
    fun6: 'Rolling a D20 for query optimization...',
    fun7: 'Summoning the data spirits...',
    fun8: 'Negotiating with the data warehouse...',
    fun9: 'Polishing the query crystals...',
    fun10: 'Herding data into neat little rows...',
  },
  zh: {
    brand: 'DL2 数据分析',
    newChat: '新对话',
    noConversations: '暂无对话',
    today: '今天',
    yesterday: '昨天',
    thisWeek: '本周',
    older: '更早',
    theme: '主题',
    dark: '深色',
    light: '浅色',
    lang: '语言',
    dataSchema: '数据表结构',
    loading: '加载中...',
    rename: '重命名',
    delete: '删除',
    deleteConfirm: '确定删除此对话？此操作无法撤销。',
    cancel: '取消',
    deleteBtn: '删除',
    collapse: '收起侧边栏',
    thinking: '思考中',
    sqlQuery: 'SQL 查询',
    copy: '复制',
    copied: '✓ 已复制',
    collapse_code: '收起',
    showAllLines: '显示全部 {n} 行',
    results: '查询结果',
    row: '行',
    rows: '行',
    chart: '图表',
    fullscreen: '全屏',
    chartView: '图表视图',
    followUp: '推荐问题',
    retry: '重试',
    inputPlaceholder: '询问任何关于 DL2 数据的问题...',
    sampleTitle: 'DL2 数据分析助手',
    sampleSubtitle: '询问关于 Dying Light 2 玩家数据的问题',
    sampleQ1: '我可以问哪些问题？',
    sampleQ2: '过去30天各平台的每日活跃用户数是多少？',
    sampleQ3: '显示所有平台的月付费率和ARPPU',
    status1: '正在分析您的问题...',
    status2: '正在查询 BigQuery...',
    status3: '正在处理数据...',
    status4: '正在生成回复...',
    status5: '即将完成...',
    fun1: '以光速处理数据中...',
    fun2: '正在礼貌地询问 BigQuery...',
    fun3: '正在清点所有僵尸...',
    fun4: '正在用饼干贿赂数据库...',
    fun5: '正在教鹦鹉写 SQL...',
    fun6: '掷 D20 骰子优化查询中...',
    fun7: '正在召唤数据之灵...',
    fun8: '正在与数据仓库谈判...',
    fun9: '正在打磨查询水晶...',
    fun10: '正在把数据赶进整齐的行列...',
  },
}

const I18nContext = createContext()

export function I18nProvider({ children }) {
  const [lang, setLang] = useState(() => localStorage.getItem('dl2-lang') || 'en')

  useEffect(() => {
    localStorage.setItem('dl2-lang', lang)
  }, [lang])

  const t = useCallback((key, params) => {
    let str = translations[lang]?.[key] || translations.en[key] || key
    if (params) {
      for (const [k, v] of Object.entries(params)) {
        str = str.replace(`{${k}}`, v)
      }
    }
    return str
  }, [lang])

  return (
    <I18nContext.Provider value={{ lang, setLang, t }}>
      {children}
    </I18nContext.Provider>
  )
}

export function useI18n() {
  return useContext(I18nContext)
}

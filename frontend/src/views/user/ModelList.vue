<template>
  <div class="model-list-page">
    <div class="page-layout">
      <!-- Left Sidebar: Filters -->
      <div class="filter-sidebar">
        <div class="filter-card">
          <div class="sidebar-header">
            <h2 class="sidebar-title">发现模型</h2>
            <p class="sidebar-subtitle">探索适合您需求的 AI 能力</p>
          </div>

          <!-- Provider Filter -->
          <div class="filter-section">
            <div class="section-label">厂商来源</div>
            <div class="filter-tags">
              <div
                class="filter-tag-item"
                :class="{ active: selectedProvider === null }"
                @click="selectedProvider = null"
              >
                <div class="tag-icon-box">
                  <a-icon type="appstore" />
                </div>
                <span class="tag-label">全部</span>
                <span class="tag-badge">{{ models.length }}</span>
              </div>
              <div
                v-for="p in providerList"
                :key="p.name"
                class="filter-tag-item"
                :class="{ active: selectedProvider === p.name }"
                @click="selectedProvider = selectedProvider === p.name ? null : p.name"
              >
                <div class="tag-icon-box">
                  <img v-if="p.icon" :src="p.icon" :alt="p.label" class="provider-logo">
                  <span v-else class="provider-dot" :style="{ background: p.color }"></span>
                </div>
                <span class="tag-label">{{ p.label }}</span>
                <span class="tag-badge">{{ p.count }}</span>
              </div>
            </div>
          </div>

          <!-- Model Type Filter -->
          <div class="filter-section">
            <div class="section-label">模型类型</div>
            <div class="filter-tags">
              <div
                class="filter-tag-item"
                :class="{ active: selectedType === null }"
                @click="selectedType = null"
              >
                <span class="tag-label">全部类型</span>
              </div>
              <div
                v-for="t in typeList"
                :key="t.value"
                class="filter-tag-item"
                :class="{ active: selectedType === t.value }"
                @click="selectedType = selectedType === t.value ? null : t.value"
              >
                <a-icon :type="t.icon" class="type-icon" />
                <span class="tag-label">{{ t.label }}</span>
                <span class="tag-badge">{{ t.count }}</span>
              </div>
            </div>
          </div>

          <!-- Billing Type Filter -->
          <div class="filter-section">
            <div class="section-label">计费模式</div>
            <div class="billing-options">
              <div
                class="billing-chip"
                :class="{ active: selectedBilling === null }"
                @click="selectedBilling = null"
              >全部</div>
              <div
                class="billing-chip"
                :class="{ active: selectedBilling === 'token' }"
                @click="selectedBilling = 'token'"
              >按 Token</div>
              <div
                class="billing-chip"
                :class="{ active: selectedBilling === 'request' }"
                @click="selectedBilling = 'request'"
              >按请求</div>
              <div
                class="billing-chip"
                :class="{ active: selectedBilling === 'image_credit' }"
                @click="selectedBilling = 'image_credit'"
              >按媒体积分</div>
              <div
                class="billing-chip"
                :class="{ active: selectedBilling === 'free' }"
                @click="selectedBilling = 'free'"
              >免费</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Right Content: Search + Cards -->
      <div class="main-content">
        <!-- Search Bar Area -->
        <div class="search-header">
          <div class="search-input-wrapper">
            <a-input
              v-model="searchKeyword"
              placeholder="寻找您的 AI 模型..."
              allowClear
              class="custom-search-input"
            >
              <a-icon slot="prefix" type="search" class="search-icon" />
            </a-input>
          </div>
          <div class="stats-box">
            <span class="stat-item">
              已找到 <span class="highlight">{{ filteredModels.length }}</span> 个可用模型
            </span>
          </div>
        </div>

        <!-- Model Cards Grid -->
        <a-spin :spinning="loading" class="custom-spin">
          <div
            class="model-grid"
            v-if="filteredModels.length > 0"
          >
            <div
              v-for="model in filteredModels"
              :key="model.id"
              class="model-card-v2"
            >
              <div class="card-content">
                <div class="card-top">
                  <div class="model-avatar" :style="{ background: `linear-gradient(135deg, ${getProviderColor(model)}, ${adjustColor(getProviderColor(model), -20)})` }">
                    <img
                      v-if="getProvider(model).icon"
                      :src="getProvider(model).icon"
                      :alt="getProvider(model).label"
                      class="provider-icon"
                    >
                    <span v-else class="initial-letter">{{ getProviderLetter(model) }}</span>
                  </div>
                  <div class="model-info">
                    <div class="model-name-group">
                      <h3 class="model-name">{{ model.display_name || model.model_name }}</h3>
                      <div class="model-status-dot"></div>
                    </div>
                    <div class="provider-label">{{ getProvider(model).label }}</div>
                  </div>
                  <div class="card-actions">
                    <a-tooltip :title="copyingId === model.id ? '复制成功!' : '复制模型名称'">
                      <button
                        class="icon-btn copy-action-btn"
                        :class="{ 'success': copyingId === model.id }"
                        @click.stop="handleCopy(model)"
                      >
                        <a-icon :type="copyingId === model.id ? 'check' : 'copy'" />
                      </button>
                    </a-tooltip>
                  </div>
                </div>

                <div class="card-middle">
                  <div class="pricing-display">
                    <template v-if="model.billing_type === 'image_credit'">
                      <div class="price-item image-price">
                        <span class="label">{{ model.model_type === 'video' ? '视频消耗' : '图片消耗' }}</span>
                        <span class="value">{{ getImageCreditText(model) }}</span>
                      </div>
                    </template>
                    <template v-else-if="model.billing_type === 'request'">
                      <div class="price-item image-price">
                        <span class="label">单次请求</span>
                        <span class="value">{{ getRequestPriceText(model) }}</span>
                      </div>
                    </template>
                    <template v-else-if="model.billing_type === 'free'">
                      <div class="price-item image-price">
                        <span class="label">计费状态</span>
                        <span class="value">免费使用</span>
                      </div>
                    </template>
                    <template v-else-if="model.billing_type === 'token'">
                      <div class="price-row">
                        <div class="price-item">
                          <span class="label">Input</span>
                          <span class="value">
                            ${{ model.input_price || 0 }} <small>/1M</small>
                            <small v-if="shouldShowCnyPrice(model)" class="cny-price">= ¥{{ formatCnyPrice(model.input_price, model.cny_price_rate) }} /1M</small>
                          </span>
                        </div>
                        <div class="price-divider"></div>
                        <div class="price-item">
                          <span class="label">Output</span>
                          <span class="value">
                            ${{ model.output_price || 0 }} <small>/1M</small>
                            <small v-if="shouldShowCnyPrice(model)" class="cny-price">= ¥{{ formatCnyPrice(model.output_price, model.cny_price_rate) }} /1M</small>
                          </span>
                        </div>
                      </div>
                    </template>
                  </div>
                </div>

                <div class="card-bottom">
                  <div class="tag-group">
                    <span v-if="model.billing_type === 'image_credit'" class="glass-tag gold">按媒体积分计费</span>
                    <span v-else-if="model.billing_type === 'request'" class="glass-tag blue">按请求计费</span>
                    <span v-else-if="model.billing_type === 'token' || model.input_price > 0 || model.output_price > 0" class="glass-tag blue">按 Token 计费</span>
                    <span v-else class="glass-tag green">免费使用</span>

                    <span v-if="model.model_type === 'image'" class="glass-tag purple">图像生成</span>
                    <span v-else-if="model.model_type === 'video'" class="glass-tag purple">视频生成</span>
                    <span v-else-if="model.max_tokens" class="glass-tag grey">{{ formatTokens(model.max_tokens) }} Context</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div v-if="!loading && filteredModels.length === 0" class="empty-state">
            <a-empty description="未找到符合条件的 AI 模型" />
          </div>
        </a-spin>
      </div>
    </div>
  </div>
</template>

<script>
import { listAvailableModels } from '@/api/model'
import anthropicIcon from '@/assets/provider-icons/anthropic.svg'
import openaiIcon from '@/assets/provider-icons/openai.svg'
import googleIcon from '@/assets/provider-icons/google.svg'
import grokIcon from '@/assets/provider-icons/grok.svg'

const PROVIDER_RULES = [
  { key: 'claude', label: 'Anthropic', color: '#d97706', icon: anthropicIcon },
  { key: 'gpt', label: 'OpenAI', color: '#10a37f', icon: openaiIcon },
  { key: 'o1', label: 'OpenAI', color: '#10a37f', icon: openaiIcon },
  { key: 'o3', label: 'OpenAI', color: '#10a37f', icon: openaiIcon },
  { key: 'o4', label: 'OpenAI', color: '#10a37f', icon: openaiIcon },
  { key: 'gemini', label: 'Google', color: '#4285f4', icon: googleIcon },
  { key: 'grok', label: 'Grok', color: '#111111', icon: grokIcon },
  { key: 'deepseek', label: 'DeepSeek', color: '#0066ff' },
  { key: 'qwen', label: '通义千问', color: '#6236ff' },
  { key: 'glm', label: '智谱', color: '#3b5998' },
  { key: 'chatglm', label: '智谱', color: '#3b5998' },
  { key: 'doubao', label: '豆包', color: '#fe2c55' },
  { key: 'moonshot', label: 'Moonshot', color: '#000000' },
  { key: 'kimi', label: 'Moonshot', color: '#000000' },
  { key: 'yi', label: '零一万物', color: '#1a73e8' },
  { key: 'llama', label: 'Meta', color: '#0668E1' },
  { key: 'mistral', label: 'Mistral', color: '#ff7000' },
  { key: 'hunyuan', label: '腾讯混元', color: '#0052d9' },
  { key: 'ernie', label: '百度文心', color: '#2932e1' },
  { key: 'spark', label: '讯飞星火', color: '#0070f0' }
]

const DEFAULT_PROVIDER = { label: '其他', color: '#8c8c8c', icon: null }

const PROVIDER_ICON_MAP = {
  Anthropic: anthropicIcon,
  OpenAI: openaiIcon,
  Google: googleIcon,
  Grok: grokIcon
}

export default {
  name: 'ModelList',
  data() {
    return {
      loading: false,
      models: [],
      searchKeyword: '',
      selectedProvider: null,
      selectedType: null,
      selectedBilling: null,
      copyingId: null
    }
  },
  computed: {
    providerList() {
      const map = {}
      this.models.forEach(m => {
        const p = this.getProvider(m)
        if (!map[p.label]) {
          map[p.label] = { name: p.label, label: p.label, color: p.color, icon: p.icon, count: 0 }
        }
        map[p.label].count++
      })
      return Object.values(map).sort((a, b) => b.count - a.count)
    },
    typeList() {
      const types = [
        { value: 'chat', label: '对话', icon: 'message' },
        { value: 'embedding', label: '向量', icon: 'cluster' },
        { value: 'image', label: '图像', icon: 'picture' },
        { value: 'video', label: '视频', icon: 'video-camera' }
      ]
      return types.map(t => ({
        ...t,
        count: this.models.filter(m => (m.model_type || 'chat') === t.value).length
      })).filter(t => t.count > 0)
    },
    filteredModels() {
      let list = this.models
      if (this.searchKeyword) {
        const kw = this.searchKeyword.toLowerCase()
        list = list.filter(m =>
          m.model_name.toLowerCase().includes(kw) ||
          (m.display_name && m.display_name.toLowerCase().includes(kw))
        )
      }
      if (this.selectedProvider) {
        list = list.filter(m => this.getProvider(m).label === this.selectedProvider)
      }
      if (this.selectedType) {
        list = list.filter(m => (m.model_type || 'chat') === this.selectedType)
      }
      if (this.selectedBilling === 'token') {
        list = list.filter(m => (m.billing_type || 'token') === 'token')
      } else if (this.selectedBilling === 'request') {
        list = list.filter(m => m.billing_type === 'request')
      } else if (this.selectedBilling === 'image_credit') {
        list = list.filter(m => m.billing_type === 'image_credit')
      } else if (this.selectedBilling === 'free') {
        list = list.filter(m => (m.billing_type || 'token') === 'free')
      }
      return list
    }
  },
  mounted() {
    this.fetchModels()
  },
  methods: {
    async fetchModels() {
      this.loading = true
      try {
        const res = await listAvailableModels()
        this.models = res.data || []
      } catch (err) {
        console.error('Failed to fetch models:', err)
      } finally {
        this.loading = false
      }
    },
    getProvider(model) {
      const series = typeof model === 'object' ? String(model.model_series || '').toLowerCase() : ''
      const seriesMap = {
        gpt: 'OpenAI',
        claude: 'Anthropic',
        gemini: 'Google',
        grok: 'Grok',
        deepseek: 'DeepSeek'
      }
      if (seriesMap[series]) {
        const label = seriesMap[series]
        const matched = PROVIDER_RULES.find(rule => rule.label === label)
        if (matched) {
          return { label: matched.label, color: matched.color, icon: matched.icon || PROVIDER_ICON_MAP[matched.label] || null }
        }
      }
      const modelName = typeof model === 'object' ? model.model_name : model
      const name = (modelName || '').toLowerCase()
      for (const rule of PROVIDER_RULES) {
        if (name.startsWith(rule.key)) {
          return { label: rule.label, color: rule.color, icon: rule.icon || PROVIDER_ICON_MAP[rule.label] || null }
        }
      }
      return DEFAULT_PROVIDER
    },
    getProviderColor(model) {
      return this.getProvider(model).color
    },
    getProviderLetter(model) {
      return this.getProvider(model).label.charAt(0).toUpperCase()
    },
    formatTokens(n) {
      if (n >= 1000000) return (n / 1000000).toFixed(0) + 'M'
      if (n >= 1000) return (n / 1000).toFixed(0) + 'K'
      return n
    },
    getImageCreditText(model) {
      if ((model.billing_type || 'token') === 'request') {
        return this.getRequestPriceText(model)
      }
      const rules = Array.isArray(model.image_resolution_rules) ? model.image_resolution_rules.filter(item => Number(item.enabled) === 1) : []
      if (rules.length) {
        const sorted = [...rules].sort((a, b) => Number(a.sort_order || 0) - Number(b.sort_order || 0))
        const defaultRule = sorted.find(item => Number(item.is_default) === 1) || sorted[0]
        return `${defaultRule.resolution_code} 起 ${Number(defaultRule.credit_cost || 0)} 积分/次`
      }
      const credits = Number(model.image_credit_multiplier || 1)
      return `${credits} 积分/次`
    },
    getRequestPriceText(model) {
      return `$${Number(model.request_price || 0).toFixed(6)} / 次`
    },
    shouldShowCnyPrice(model) {
      return Boolean(model && model.cny_price_enabled && Number(model.cny_price_rate) > 0)
    },
    formatCnyPrice(price, rate) {
      const value = Number(price || 0) / Number(rate || 1)
      return value.toFixed(6).replace(/\.?(0+)$/, '')
    },
    handleCopy(model) {
      this.copyText(model.model_name)
      this.copyingId = model.id
      setTimeout(() => {
        this.copyingId = null
      }, 2000)
    },
    copyText(text) {
      if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
          this.$message.success('模型名称已复制')
        })
      } else {
        const ta = document.createElement('textarea')
        ta.value = text
        ta.style.position = 'fixed'
        ta.style.opacity = '0'
        document.body.appendChild(ta)
        ta.select()
        document.execCommand('copy')
        document.body.removeChild(ta)
        this.$message.success('模型名称已复制')
      }
    },
    adjustColor(color, percent) {
      if (!color || color.startsWith('var')) return color
      const num = parseInt(color.replace('#', ''), 16),
        amt = Math.round(2.55 * percent),
        R = (num >> 16) + amt,
        G = (num >> 8 & 0x00FF) + amt,
        B = (num & 0x0000FF) + amt
      return '#' + (0x1000000 + (R < 255 ? R < 1 ? 0 : R : 255) * 0x10000 + (G < 255 ? G < 1 ? 0 : G : 255) * 0x100 + (B < 255 ? B < 1 ? 0 : B : 255)).toString(16).slice(1)
    }
  }
}
</script>

<style lang="less" scoped>
.model-list-page {
  position: relative;
  padding: 0;
  background: transparent;

  .page-layout {
    display: flex;
    gap: 16px;
    align-items: flex-start;
    position: relative;
    z-index: 1;
    max-width: 1360px;
    margin: 0 auto;
    padding: 0;
  }

  /* ===== Left Sidebar ===== */
  .filter-sidebar {
    width: 236px;
    flex-shrink: 0;
    position: sticky;
    top: 16px;
  }

  .filter-card {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    padding: 18px 16px;
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  }

  .sidebar-header {
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));

    .sidebar-title {
      font-size: 18px;
      font-weight: 700;
      letter-spacing: -0.02em;
      color: var(--ios-label-primary, #1c1c1e);
      margin: 0 0 2px;
      line-height: 1.25;
    }

    .sidebar-subtitle {
      font-size: 12px;
      color: var(--ios-label-tertiary, #6e6e73);
      margin: 0;
    }
  }

  .filter-section {
    margin-bottom: 16px;

    &:last-child {
      margin-bottom: 0;
    }

    .section-label {
      font-size: 11px;
      font-weight: 600;
      color: var(--ios-label-quaternary, #8e8e93);
      text-transform: uppercase;
      letter-spacing: 0.04em;
      margin-bottom: 8px;
    }
  }

  .filter-tags {
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .filter-tag-item {
    display: flex;
    align-items: center;
    gap: 9px;
    padding: 7px 10px;
    border-radius: 10px;
    cursor: pointer;
    transition: background-color 0.14s ease, color 0.14s ease;
    position: relative;

    &:hover {
      background: var(--ios-hover-bg, rgba(118, 118, 128, 0.065));
    }

    &.active {
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));

      .tag-label {
        color: var(--ios-blue, #007aff);
        font-weight: 600;
      }

      .tag-badge {
        background: var(--ios-blue, #007aff);
        color: #ffffff;
      }

      .type-icon {
        color: var(--ios-blue, #007aff);
      }
    }

    .tag-icon-box {
      width: 20px;
      height: 20px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      color: var(--ios-label-secondary, #48484a);

      .provider-logo {
        width: 16px;
        height: 16px;
        object-fit: contain;
      }

      .provider-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
      }
    }

    .tag-label {
      font-size: 13px;
      color: var(--ios-label-secondary, #48484a);
      flex: 1;
      min-width: 0;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .tag-badge {
      font-size: 11px;
      font-variant-numeric: tabular-nums;
      color: var(--ios-label-tertiary, #6e6e73);
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      padding: 1px 7px;
      border-radius: 999px;
      min-width: 22px;
      text-align: center;
      flex-shrink: 0;
    }

    .type-icon {
      font-size: 13px;
      color: var(--ios-label-tertiary, #6e6e73);
      flex-shrink: 0;
    }
  }

  .billing-options {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  .billing-chip {
    padding: 4px 11px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 500;
    color: var(--ios-label-secondary, #48484a);
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border: 0.5px solid transparent;
    cursor: pointer;
    white-space: nowrap;
    transition: background-color 0.14s ease, color 0.14s ease, border-color 0.14s ease;

    &:hover {
      color: var(--ios-blue, #007aff);
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    }

    &.active {
      background: var(--ios-blue, #007aff);
      color: #ffffff;
      font-weight: 600;
    }
  }

  /* ===== Main Content ===== */
  .main-content {
    flex: 1;
    min-width: 0;
    width: 100%;
  }

  .search-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px 16px;
    margin-bottom: 16px;
  }

  .search-input-wrapper {
    flex: 1 1 280px;
    max-width: 480px;
    min-width: 0;

    .custom-search-input {
      /deep/ .ant-input {
        height: 42px;
        border-radius: 12px !important;
        border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
        padding-left: 38px;
        font-size: 14px;
        background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
        box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
        transition: border-color 0.16s ease, box-shadow 0.16s ease, background-color 0.16s ease;

        &:focus {
          background: #ffffff;
          border-color: var(--ios-blue, #007aff);
          box-shadow: 0 0 0 3px var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        }
      }
    }

    .search-icon {
      font-size: 16px;
      color: var(--ios-label-quaternary, #8e8e93);
      transition: color 0.16s ease;
    }

    &:focus-within .search-icon {
      color: var(--ios-blue, #007aff);
    }
  }

  .stats-box {
    font-size: 13px;
    color: var(--ios-label-tertiary, #6e6e73);
    white-space: nowrap;
    font-variant-numeric: tabular-nums;

    .highlight {
      color: var(--ios-blue, #007aff);
      font-weight: 700;
      margin: 0 2px;
    }
  }

  /* ===== Model Cards Grid ===== */
  .model-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(~"min(100%, 290px)", 1fr));
    gap: 14px;
  }

  .model-card-v2 {
    position: relative;
    border-radius: 18px;
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    min-width: 0;
    transition: transform 0.16s ease, border-color 0.16s ease, box-shadow 0.16s ease, background-color 0.16s ease;

    &:hover {
      transform: translateY(-1px);
      background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
      box-shadow: var(--card-hover-shadow), var(--ios-specular-top);
      border-color: rgba(0, 122, 255, 0.25);
    }

    .card-content {
      padding: 16px;
      display: flex;
      flex-direction: column;
      height: 100%;
      gap: 14px;
    }

    .card-top {
      display: flex;
      align-items: center;
      gap: 12px;
      min-width: 0;
    }

    .model-avatar {
      width: 42px;
      height: 42px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #ffffff;
      font-size: 17px;
      font-weight: 700;
      flex-shrink: 0;

      .provider-icon {
        width: 24px;
        height: 24px;
        object-fit: contain;
        filter: brightness(0) invert(1);
      }
    }

    .model-info {
      flex: 1;
      min-width: 0;
    }

    .model-name-group {
      display: flex;
      align-items: center;
      gap: 6px;
      margin-bottom: 2px;

      .model-name {
        font-size: 14.5px;
        font-weight: 600;
        color: var(--ios-label-primary, #1c1c1e);
        margin: 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .model-status-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: var(--ios-green-dot, #34c759);
        flex-shrink: 0;
      }
    }

    .provider-label {
      font-size: 12px;
      color: var(--ios-label-tertiary, #6e6e73);
      font-weight: 500;
    }

    .icon-btn {
      width: 32px;
      height: 32px;
      border-radius: 9px;
      border: 0.5px solid transparent;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      color: var(--ios-label-secondary, #48484a);
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      transition: background-color 0.14s ease, color 0.14s ease;

      &:hover {
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        color: var(--ios-blue, #007aff);
      }

      &.success {
        background: var(--ios-green-dot, #34c759);
        color: #ffffff;
      }
    }

    .card-middle {
      flex: 1;
    }

    .pricing-display {
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      border-radius: 12px;
      padding: 10px 12px;

      .price-row {
        display: grid;
        grid-template-columns: minmax(0, 1fr) 0.5px minmax(0, 1fr);
        align-items: stretch;
        gap: 12px;
      }

      .price-divider {
        width: 0.5px;
        background: var(--ios-hairline-strong, rgba(60, 60, 67, 0.16));
      }

      .price-item {
        display: flex;
        flex-direction: column;
        gap: 2px;
        min-width: 0;

        .label {
          font-size: 10.5px;
          color: var(--ios-label-tertiary, #6e6e73);
          text-transform: uppercase;
          letter-spacing: 0.04em;
          font-weight: 600;
        }

        .value {
          font-size: 13.5px;
          font-weight: 700;
          color: var(--ios-label-primary, #1c1c1e);
          font-family: var(--ios-font-mono);
          font-variant-numeric: tabular-nums;
          word-break: break-word;

          small {
            font-size: 10.5px;
            font-weight: 400;
            color: var(--ios-label-tertiary, #6e6e73);
          }

          .cny-price {
            display: block;
            color: var(--ios-green, #248a3d);
            line-height: 1.4;
            font-size: 11px;
            font-weight: 500;
          }
        }
      }

      .image-price {
        align-items: flex-start;
      }
    }

    .tag-group {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }

    .glass-tag {
      padding: 2px 9px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 500;
      line-height: 18px;

      &.blue {
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        color: var(--ios-blue, #007aff);
      }

      &.gold {
        background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
        color: var(--ios-orange, #c96a00);
      }

      &.green {
        background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
        color: var(--ios-green, #248a3d);
      }

      &.purple {
        background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
        color: var(--ios-indigo, #5856d6);
      }

      &.grey {
        background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
        color: var(--ios-label-secondary, #48484a);
      }
    }
  }

  .empty-state {
    padding: 60px 16px;
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
  }

  /* ===== Responsive (Tablet & Mobile Compact Horizontal Pills) ===== */
  @media (max-width: 900px) {
    .page-layout {
      flex-direction: column;
      gap: 14px;
    }

    .filter-sidebar {
      width: 100%;
      position: static;
    }

    .filter-card {
      padding: 14px;
      border-radius: 16px;

      .sidebar-header {
        margin-bottom: 12px;
        padding-bottom: 10px;
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 6px;

        .sidebar-title {
          font-size: 17px;
          margin: 0;
        }
      }

      .filter-section {
        margin-bottom: 12px;

        .section-label {
          margin-bottom: 6px;
        }
      }
    }

    .filter-tags {
      flex-direction: row;
      flex-wrap: nowrap;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      gap: 6px;
      padding-bottom: 2px;
    }

    .filter-tag-item {
      flex: 0 0 auto;
      padding: 5px 10px;
      border-radius: 999px;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      gap: 6px;

      &.active {
        background: var(--ios-blue, #007aff);

        .tag-label {
          color: #ffffff;
        }

        .tag-badge {
          background: rgba(255, 255, 255, 0.25);
          color: #ffffff;
        }

        .type-icon,
        .tag-icon-box {
          color: #ffffff;
        }
      }

      .tag-icon-box {
        width: 16px;
        height: 16px;

        .provider-logo {
          width: 14px;
          height: 14px;
        }
      }

      .tag-label {
        font-size: 12.5px;
      }

      .tag-badge {
        font-size: 10.5px;
        min-width: 18px;
        padding: 0 5px;
      }
    }

    .billing-options {
      flex-wrap: nowrap;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      padding-bottom: 2px;
    }
  }

  @media (max-width: 768px) {
    .search-header {
      gap: 8px;
      margin-bottom: 12px;
    }

    .search-input-wrapper {
      flex: 1 1 100%;
      max-width: 100%;
    }

    .model-grid {
      gap: 12px;
    }

    .model-card-v2 {
      border-radius: 16px;

      .card-content {
        padding: 14px;
        gap: 12px;
      }
    }
  }
}
</style>

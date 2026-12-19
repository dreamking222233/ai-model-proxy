<template>
  <div class="redemption-manage">
    <!-- Page Header with Gradient -->
    <div class="page-header">
      <div class="header-content">
        <h2 class="page-title">兑换码管理</h2>
        <p class="page-subtitle">管理和生成系统兑换码</p>
      </div>
      <div class="header-actions">
        <a-button type="primary" @click="showCreateModal" class="action-btn">
          <a-icon type="plus" />
          生成兑换码
        </a-button>
        <a-button @click="showBatchCreateModal" class="action-btn">
          <a-icon type="file-add" />
          批量生成
        </a-button>
        <a-button @click="handleExport" class="action-btn" :loading="exportLoading">
          <a-icon type="download" />
          导出数据
        </a-button>
      </div>
    </div>

    <!-- Statistics Cards -->
    <div class="stats-container">
      <div class="stat-card stat-card-unused">
        <div class="stat-icon">
          <a-icon type="gift" />
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ statistics.unused }}</div>
          <div class="stat-label">未使用</div>
        </div>
      </div>
      <div class="stat-card stat-card-used">
        <div class="stat-icon">
          <a-icon type="check-circle" />
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ statistics.used }}</div>
          <div class="stat-label">已使用</div>
        </div>
      </div>
      <div class="stat-card stat-card-expired">
        <div class="stat-icon">
          <a-icon type="clock-circle" />
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ statistics.expired }}</div>
          <div class="stat-label">已过期</div>
        </div>
      </div>
      <div class="stat-card stat-card-total">
        <div class="stat-icon">
          <a-icon type="dollar" />
        </div>
        <div class="stat-content">
          <div class="stat-value">${{ statistics.totalAmount.toFixed(2) }}</div>
          <div class="stat-label">总金额</div>
        </div>
      </div>
    </div>

    <!-- Filters -->
    <a-card class="filter-card">
      <a-form layout="inline" class="filter-form">
        <a-form-item label="状态" class="filter-item-status">
          <a-select v-model="filters.status" @change="fetchCodes" class="filter-select">
            <a-select-option value="">
              <a-icon type="appstore" /> 全部
            </a-select-option>
            <a-select-option value="unused">
              <a-icon type="gift" /> 未使用
            </a-select-option>
            <a-select-option value="used">
              <a-icon type="check-circle" /> 已使用
            </a-select-option>
            <a-select-option value="expired">
              <a-icon type="clock-circle" /> 已过期
            </a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item>
          <a-button type="primary" @click="fetchCodes" class="search-btn">
            <a-icon type="search" />
            查询
          </a-button>
        </a-form-item>
      </a-form>
    </a-card>

    <!-- Table -->
    <div class="table-card">
      <a-table
        :columns="displayColumns"
        :dataSource="codes"
        :loading="loading"
        :pagination="pagination"
        @change="handleTableChange"
        rowKey="id"
        :scroll="{ x: 1260 }"
        class="redemption-table"
        :locale="{ emptyText: emptyContent }"
      >
      <template slot="code" slot-scope="text">
        <div class="code-cell">
          <span class="code-text">{{ text }}</span>
          <a-tooltip title="复制兑换码">
            <a-icon
              type="copy"
              class="copy-icon"
              @click="copyCode(text)"
              :class="{ 'copy-success': copiedCode === text }"
            />
          </a-tooltip>
        </div>
      </template>

      <template slot="amount" slot-scope="text">
        <span class="amount-cell">
          <span class="currency-symbol">$</span>
          <span class="amount-value">{{ text.toFixed(4) }}</span>
        </span>
      </template>

      <template slot="status" slot-scope="text">
        <a-tag :class="['status-tag', `status-${text}`]">
          <a-icon v-if="text === 'unused'" type="gift" />
          <a-icon v-else-if="text === 'used'" type="check-circle" />
          <a-icon v-else-if="text === 'expired'" type="clock-circle" />
          {{ getStatusText(text) }}
        </a-tag>
      </template>

      <template slot="expires_at" slot-scope="text">
        <span v-if="text">{{ formatUtcTime(text) }}</span>
        <span v-else class="permanent-tag">
          <a-icon type="infinity" /> 永久有效
        </span>
      </template>

      <template slot="used_at" slot-scope="text">
        <span v-if="text">{{ formatUtcTime(text) }}</span>
        <span v-else class="empty-text">-</span>
      </template>

      <template slot="created_at" slot-scope="text">
        <span v-if="text">{{ formatTime(text) }}</span>
        <span v-else class="empty-text">-</span>
      </template>

      <template slot="username" slot-scope="text, record">
        <span v-if="text" class="username-text">{{ text }}</span>
        <span v-else-if="record.used_by" class="user-id-text">ID: {{ record.used_by }}</span>
        <span v-else class="empty-text">-</span>
      </template>

      <template slot="action" slot-scope="text, record">
        <div class="action-cell">
          <a-tooltip title="预览详情">
            <a @click="showPreview(record)" class="action-link">
              <a-icon type="eye" />
            </a>
          </a-tooltip>
          <a-popconfirm
            v-if="record.status === 'used' && record.used_by"
            title="重置后，该用户可再次兑换一个新的兑换码，确定继续？"
            @confirm="handleResetUser(record)"
          >
            <a-tooltip title="重置该用户兑换资格">
              <a class="action-link action-reset">
                <a-icon type="redo" />
              </a>
            </a-tooltip>
          </a-popconfirm>
          <a-popconfirm
            v-if="record.status === 'unused'"
            title="确定删除此兑换码？"
            @confirm="handleDelete(record.id)"
          >
            <a class="action-link action-delete">
              <a-icon type="delete" />
            </a>
          </a-popconfirm>
        </div>
      </template>
      </a-table>
    </div>

    <!-- Create Modal -->
    <a-modal
      v-model="createModalVisible"
      title="生成兑换码"
      @ok="handleCreate"
      :confirmLoading="createLoading"
      class="create-modal"
    >
      <a-form :form="createForm" :label-col="{ xs: 24, sm: 6 }" :wrapper-col="{ xs: 24, sm: 16 }">
        <a-form-item label="兑换金额">
          <a-input-number
            v-decorator="['amount', { rules: [{ required: true, message: '请输入兑换金额' }] }]"
            :min="0.01"
            :step="1"
            :precision="2"
            style="width: 100%"
            placeholder="请输入金额（美元）"
          />
        </a-form-item>
        <a-form-item label="有效期">
          <a-input-number
            v-decorator="['expires_days']"
            :min="1"
            :max="365"
            style="width: 100%"
            placeholder="留空表示永久有效"
          >
            <template slot="addonAfter">天</template>
          </a-input-number>
        </a-form-item>
      </a-form>

      <!-- Success Animation -->
      <div v-if="showSuccessAnimation" class="success-animation">
        <a-icon type="check-circle" class="success-icon" />
        <p class="success-text">兑换码生成成功！</p>
      </div>
    </a-modal>

    <!-- Batch Create Modal -->
    <a-modal
      v-model="batchCreateModalVisible"
      title="批量生成兑换码"
      @ok="handleBatchCreate"
      :confirmLoading="batchCreateLoading"
      width="650px"
      class="batch-create-modal"
    >
      <a-form :form="batchCreateForm" :label-col="{ xs: 24, sm: 6 }" :wrapper-col="{ xs: 24, sm: 16 }">
        <a-form-item label="兑换金额">
          <a-input-number
            v-decorator="['amount', { rules: [{ required: true, message: '请输入兑换金额' }] }]"
            :min="0.01"
            :step="1"
            :precision="2"
            style="width: 100%"
            placeholder="请输入金额（美元）"
          />
        </a-form-item>
        <a-form-item label="生成数量">
          <a-input-number
            v-decorator="['count', { rules: [{ required: true, message: '请输入生成数量' }], initialValue: 10 }]"
            :min="1"
            :max="1000"
            style="width: 100%"
            placeholder="最多1000个"
          />
        </a-form-item>
        <a-form-item label="有效期">
          <a-input-number
            v-decorator="['expires_days']"
            :min="1"
            :max="365"
            style="width: 100%"
            placeholder="留空表示永久有效"
          >
            <template slot="addonAfter">天</template>
          </a-input-number>
        </a-form-item>
      </a-form>

      <!-- Generated Codes Display -->
      <transition name="slide-fade">
        <div v-if="generatedCodes.length > 0" class="generated-codes-container">
          <a-divider>生成的兑换码</a-divider>
          <div class="codes-list">
            <div
              v-for="(code, index) in generatedCodes"
              :key="index"
              class="code-item"
              :style="{ animationDelay: `${index * 0.05}s` }"
            >
              <span class="code-index">{{ index + 1 }}.</span>
              <span class="code-value">{{ code.code }}</span>
              <a-icon
                type="copy"
                class="code-copy-icon"
                @click="copyCode(code.code)"
                :class="{ 'copy-success': copiedCode === code.code }"
              />
            </div>
          </div>
          <div class="codes-actions">
            <a-button type="primary" @click="copyAllCodes" :class="{ 'copy-all-success': copyAllSuccess }">
              <a-icon :type="copyAllSuccess ? 'check' : 'copy'" />
              {{ copyAllSuccess ? '已复制' : '复制全部' }}
            </a-button>
            <a-button @click="downloadCodes">
              <a-icon type="download" />
              下载为文本
            </a-button>
          </div>
        </div>
      </transition>
    </a-modal>

    <!-- Preview Modal -->
    <a-modal
      v-model="previewModalVisible"
      title="兑换码详情"
      :footer="null"
      width="500px"
      class="preview-modal"
    >
      <div v-if="previewCode" class="preview-content">
        <div class="preview-item">
          <div class="preview-label">兑换码</div>
          <div class="preview-value code-preview">
            {{ previewCode.code }}
            <a-icon
              type="copy"
              class="preview-copy-icon"
              @click="copyCode(previewCode.code)"
            />
          </div>
        </div>
        <div class="preview-item">
          <div class="preview-label">金额</div>
          <div class="preview-value amount-preview">
            <span class="currency-symbol">$</span>{{ previewCode.amount.toFixed(4) }}
          </div>
        </div>
        <div class="preview-item">
          <div class="preview-label">状态</div>
          <div class="preview-value">
            <a-tag :class="['status-tag', `status-${previewCode.status}`]">
              {{ getStatusText(previewCode.status) }}
            </a-tag>
          </div>
        </div>
        <div class="preview-item">
          <div class="preview-label">过期时间</div>
          <div class="preview-value">
            <span v-if="previewCode.expires_at">{{ formatUtcTime(previewCode.expires_at) }}</span>
            <span v-else class="permanent-tag"><a-icon type="infinity" /> 永久有效</span>
          </div>
        </div>
        <div class="preview-item" v-if="previewCode.used_at">
          <div class="preview-label">使用时间</div>
          <div class="preview-value">{{ formatUtcTime(previewCode.used_at) }}</div>
        </div>
        <div class="preview-item" v-if="previewCode.username || previewCode.used_by">
          <div class="preview-label">使用者</div>
          <div class="preview-value">
            <span v-if="previewCode.username" class="username-text">{{ previewCode.username }}</span>
            <span v-else class="user-id-text">ID: {{ previewCode.used_by }}</span>
          </div>
        </div>
        <div class="preview-item">
          <div class="preview-label">创建时间</div>
          <div class="preview-value">{{ formatTime(previewCode.created_at) }}</div>
        </div>
      </div>
    </a-modal>
  </div>
</template>

<script>
import {
  listRedemptionCodes,
  createRedemptionCode,
  batchCreateRedemptionCodes,
  deleteRedemptionCode,
  resetUserRedemption
} from '@/api/redemption'
import { formatDate, formatUtcDate } from '@/utils'

export default {
  name: 'RedemptionManage',
  data() {
    return {
      isMobile: typeof window !== 'undefined' ? window.innerWidth <= 768 : false,
      loading: false,
      codes: [],
      filters: {
        status: ''
      },
      pagination: {
        current: 1,
        pageSize: 20,
        total: 0,
        showSizeChanger: true,
        showTotal: (total) => `共 ${total} 条`
      },
      columns: [
        { title: '兑换码', dataIndex: 'code', key: 'code', width: 220, scopedSlots: { customRender: 'code' } },
        { title: '金额', dataIndex: 'amount', key: 'amount', width: 140, scopedSlots: { customRender: 'amount' } },
        { title: '状态', dataIndex: 'status', key: 'status', width: 120, scopedSlots: { customRender: 'status' } },
        { title: '过期时间', dataIndex: 'expires_at', key: 'expires_at', width: 180, scopedSlots: { customRender: 'expires_at' } },
        { title: '使用时间', dataIndex: 'used_at', key: 'used_at', width: 180, scopedSlots: { customRender: 'used_at' } },
        { title: '使用者', dataIndex: 'username', key: 'username', width: 120, scopedSlots: { customRender: 'username' } },
        { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 180, scopedSlots: { customRender: 'created_at' } },
        { title: '操作', key: 'action', width: 120, fixed: 'right', scopedSlots: { customRender: 'action' } }
      ],
      createModalVisible: false,
      createForm: this.$form.createForm(this),
      createLoading: false,
      batchCreateModalVisible: false,
      batchCreateForm: this.$form.createForm(this),
      batchCreateLoading: false,
      generatedCodes: [],
      copiedCode: null,
      copyAllSuccess: false,
      showSuccessAnimation: false,
      previewModalVisible: false,
      previewCode: null,
      exportLoading: false,
      resetLoadingUserId: null,
      statistics: {
        unused: 0,
        used: 0,
        expired: 0,
        totalAmount: 0
      }
    }
  },
  computed: {
    displayColumns() {
      if (!this.isMobile) return this.columns
      return this.columns.map(col => {
        if (!col.fixed) return col
        const next = { ...col }
        delete next.fixed
        return next
      })
    },
    emptyContent() {
      return (
        <div class="empty-state">
          <a-icon type="inbox" style="font-size: 64px; color: #d9d9d9; margin-bottom: 16px;" />
          <p style="color: #8c8c8c; font-size: 14px;">暂无兑换码数据</p>
        </div>
      )
    }
  },
  created() {
    this.fetchCodes()
  },
  mounted() {
    this.handleResize()
    window.addEventListener('resize', this.handleResize)
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.handleResize)
  },
  methods: {
    handleResize() {
      this.isMobile = window.innerWidth <= 768
    },
    async fetchCodes() {
      this.loading = true
      try {
        const params = {
          page: this.pagination.current,
          page_size: this.pagination.pageSize,
          status: this.filters.status || undefined
        }
        const res = await listRedemptionCodes(params)
        const data = res.data || {}
        this.codes = data.list || []
        this.pagination.total = data.total || 0
        this.calculateStatistics()
      } catch (e) {
        // error handled by interceptor
      } finally {
        this.loading = false
      }
    },
    calculateStatistics() {
      this.statistics = {
        unused: 0,
        used: 0,
        expired: 0,
        totalAmount: 0
      }
      this.codes.forEach(code => {
        if (code.status === 'unused') this.statistics.unused++
        else if (code.status === 'used') this.statistics.used++
        else if (code.status === 'expired') this.statistics.expired++
        this.statistics.totalAmount += code.amount
      })
    },
    handleTableChange(pagination) {
      this.pagination.current = pagination.current
      this.pagination.pageSize = pagination.pageSize
      this.fetchCodes()
    },
    showCreateModal() {
      this.createModalVisible = true
      this.createForm.resetFields()
      this.showSuccessAnimation = false
    },
    async handleCreate() {
      this.createForm.validateFields(async (err, values) => {
        if (err) return
        this.createLoading = true
        try {
          await createRedemptionCode(values)
          this.showSuccessAnimation = true
          setTimeout(() => {
            this.$message.success('兑换码生成成功')
            this.createModalVisible = false
            this.showSuccessAnimation = false
            this.fetchCodes()
          }, 1500)
        } catch (e) {
          // error handled by interceptor
        } finally {
          this.createLoading = false
        }
      })
    },
    showBatchCreateModal() {
      this.batchCreateModalVisible = true
      this.batchCreateForm.resetFields()
      this.generatedCodes = []
      this.copyAllSuccess = false
    },
    async handleBatchCreate() {
      this.batchCreateForm.validateFields(async (err, values) => {
        if (err) return
        this.batchCreateLoading = true
        try {
          const res = await batchCreateRedemptionCodes(values)
          this.generatedCodes = res.data || []
          this.$message.success(`成功生成 ${this.generatedCodes.length} 个兑换码`)
          this.fetchCodes()
        } catch (e) {
          // error handled by interceptor
        } finally {
          this.batchCreateLoading = false
        }
      })
    },
    copyCode(code) {
      navigator.clipboard.writeText(code).then(() => {
        this.copiedCode = code
        this.$message.success('已复制到剪贴板')
        setTimeout(() => {
          this.copiedCode = null
        }, 2000)
      })
    },
    copyAllCodes() {
      const text = this.generatedCodes.map(c => c.code).join('\n')
      navigator.clipboard.writeText(text).then(() => {
        this.copyAllSuccess = true
        this.$message.success('已复制全部兑换码到剪贴板')
        setTimeout(() => {
          this.copyAllSuccess = false
        }, 2000)
      })
    },
    downloadCodes() {
      const text = this.generatedCodes.map((c, i) => `${i + 1}. ${c.code}`).join('\n')
      const blob = new Blob([text], { type: 'text/plain' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `redemption-codes-${Date.now()}.txt`
      a.click()
      URL.revokeObjectURL(url)
      this.$message.success('下载成功')
    },
    async handleExport() {
      this.exportLoading = true
      try {
        const params = {
          page: 1,
          page_size: 10000,
          status: this.filters.status || undefined
        }
        const res = await listRedemptionCodes(params)
        const data = res.data || {}
        const codes = data.list || []

        const csvContent = [
          ['兑换码', '金额', '状态', '过期时间', '使用时间', '使用者', '创建时间'].join(','),
          ...codes.map(code => [
            code.code,
            code.amount,
            this.getStatusText(code.status),
            code.expires_at ? this.formatUtcTime(code.expires_at) : '永久有效',
            code.used_at ? this.formatUtcTime(code.used_at) : '-',
            code.username || code.used_by || '-',
            code.created_at ? this.formatTime(code.created_at) : '-'
          ].join(','))
        ].join('\n')

        const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' })
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `redemption-codes-export-${Date.now()}.csv`
        a.click()
        URL.revokeObjectURL(url)
        this.$message.success('导出成功')
      } catch (e) {
        this.$message.error('导出失败')
      } finally {
        this.exportLoading = false
      }
    },
    showPreview(record) {
      this.previewCode = record
      this.previewModalVisible = true
    },
    async handleResetUser(record) {
      if (!record.used_by) {
        this.$message.warning('该兑换码缺少用户信息，无法重置')
        return
      }
      this.resetLoadingUserId = record.used_by
      try {
        const res = await resetUserRedemption({ user_id: record.used_by })
        const data = res.data || {}
        const username = record.username || data.username || `ID:${record.used_by}`
        this.$message.success(`${username} 的兑换资格已重置，当前剩余 ${data.remaining_redeem_count || 0} 次`)
      } catch (e) {
        // error handled by interceptor
      } finally {
        this.resetLoadingUserId = null
      }
    },
    async handleDelete(id) {
      try {
        await deleteRedemptionCode(id)
        this.$message.success('删除成功')
        this.fetchCodes()
      } catch (e) {
        // error handled by interceptor
      }
    },
    getStatusText(status) {
      const statusMap = {
        unused: '未使用',
        used: '已使用',
        expired: '已过期'
      }
      return statusMap[status] || status
    },
    formatTime(time) {
      if (!time) return '-'
      return formatDate(time)
    },
    formatUtcTime(time) {
      if (!time) return '-'
      return formatUtcDate(time)
    }
  }
}
</script>

<style lang="less" scoped>
.redemption-manage {
  padding: 0;

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    margin-bottom: 16px;

    .header-content {
      min-width: 0;

      .page-title {
        font-size: 22px;
        font-weight: 700;
        letter-spacing: -0.025em;
        color: var(--ios-label-primary, #1c1c1e);
        margin: 0;
        line-height: 1.25;
      }

      .page-subtitle {
        font-size: 13px;
        color: var(--ios-label-tertiary, #6e6e73);
        margin: 4px 0 0;
      }
    }

    .header-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
  }

  .stats-container {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 16px;

    .stat-card {
      min-width: 0;
      background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      border-radius: 18px;
      padding: 18px;
      display: flex;
      align-items: center;
      gap: 14px;
      box-shadow: var(--ios-shadow-card), var(--ios-specular-top);

      .stat-icon {
        width: 44px;
        height: 44px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        flex-shrink: 0;
      }

      .stat-content {
        flex: 1;
        min-width: 0;

        .stat-value {
          font-size: 24px;
          font-weight: 700;
          letter-spacing: -0.02em;
          line-height: 1.2;
          margin-bottom: 2px;
          font-variant-numeric: tabular-nums;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }

        .stat-label {
          font-size: 12.5px;
          color: var(--ios-label-tertiary, #6e6e73);
        }
      }

      &.stat-card-unused {
        .stat-icon {
          background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
          color: var(--ios-green, #248a3d);
        }

        .stat-value {
          color: var(--ios-green, #248a3d);
        }
      }

      &.stat-card-used {
        .stat-icon {
          background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
          color: var(--ios-blue, #007aff);
        }

        .stat-value {
          color: var(--ios-blue, #007aff);
        }
      }

      &.stat-card-expired {
        .stat-icon {
          background: var(--ios-red-tint, rgba(255, 59, 48, 0.11));
          color: var(--ios-red, #d70015);
        }

        .stat-value {
          color: var(--ios-red, #d70015);
        }
      }

      &.stat-card-total {
        .stat-icon {
          background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
          color: var(--ios-orange, #c96a00);
        }

        .stat-value {
          color: var(--ios-label-primary, #1c1c1e);
        }
      }
    }
  }

  .filter-card {
    margin-bottom: 16px;
    border-radius: 18px;
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);

    .filter-form {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px 12px;

      /deep/ .ant-form-item {
        margin-right: 0;
        margin-bottom: 0;
      }
    }

    .filter-select {
      width: 140px;
    }
  }

  .table-card {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    padding: 4px 0 8px;
    overflow: hidden;
  }

  .redemption-table {
    /deep/ .ant-table-tbody > tr > td {
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    }

    /deep/ .ant-table-tbody > tr:hover > td {
      background: var(--ios-hover-bg, rgba(118, 118, 128, 0.065)) !important;
    }

    /deep/ .ant-table-pagination.ant-pagination {
      padding: 0 16px;
    }

    .code-cell {
      display: flex;
      align-items: center;
      gap: 8px;

      .code-text {
        font-family: var(--ios-font-mono);
        font-variant-numeric: tabular-nums;
        font-size: 12.5px;
        padding: 3px 8px;
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        border: 0.5px solid rgba(0, 122, 255, 0.18);
        border-radius: 6px;
        color: var(--ios-blue, #007aff);
        font-weight: 600;
        word-break: break-all;
      }

      .copy-icon {
        cursor: pointer;
        color: var(--ios-label-tertiary, #6e6e73);
        font-size: 15px;
        flex-shrink: 0;

        &:hover {
          color: var(--ios-blue, #007aff);
        }

        &.copy-success {
          color: var(--ios-green, #248a3d);
        }
      }
    }

    .amount-cell {
      display: inline-flex;
      align-items: baseline;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
      color: var(--ios-green, #248a3d);

      .currency-symbol {
        font-size: 12px;
        margin-right: 1px;
      }

      .amount-value {
        font-size: 14px;
      }
    }

    .status-tag {
      border: none;
      padding: 0 10px;
      line-height: 22px;
      border-radius: 999px;
      font-weight: 500;
      display: inline-flex;
      align-items: center;
      gap: 5px;

      &.status-unused {
        background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
        color: var(--ios-green, #248a3d);
      }

      &.status-used {
        background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
        color: var(--ios-label-secondary, #48484a);
      }

      &.status-expired {
        background: var(--ios-red-tint, rgba(255, 59, 48, 0.11));
        color: var(--ios-red, #d70015);
      }
    }

    .permanent-tag {
      color: var(--ios-blue, #007aff);
      font-weight: 500;
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }

    .empty-text {
      color: var(--ios-label-quaternary, #8e8e93);
    }

    .username-text {
      color: var(--ios-label-primary, #1c1c1e);
      font-weight: 500;
    }

    .user-id-text {
      color: var(--ios-label-tertiary, #6e6e73);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
    }

    .action-cell {
      display: flex;
      align-items: center;
      gap: 12px;

      .action-link {
        color: var(--ios-blue, #007aff);
        font-size: 15px;

        &.action-reset {
          color: var(--ios-orange, #c96a00);
        }

        &.action-delete {
          color: var(--ios-red, #d70015);
        }
      }
    }
  }

  .empty-state {
    padding: 48px 16px;
    text-align: center;
  }

  .create-modal,
  .batch-create-modal,
  .preview-modal {
    /deep/ .ant-modal-content {
      border-radius: 20px;
      overflow: hidden;
    }

    /deep/ .ant-modal-header {
      background: transparent;
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      padding: 16px 22px;

      .ant-modal-title {
        color: var(--ios-label-primary, #1c1c1e);
        font-weight: 600;
        font-size: 16px;
      }
    }
  }

  .success-animation {
    text-align: center;
    padding: 28px 16px 12px;

    .success-icon {
      font-size: 48px;
      color: var(--ios-green-dot, #34c759);
    }

    .success-text {
      margin-top: 12px;
      font-size: 15px;
      color: var(--ios-green, #248a3d);
      font-weight: 600;
    }
  }

  .generated-codes-container {
    margin-top: 20px;

    .codes-list {
      max-height: 360px;
      overflow-y: auto;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      padding: 12px;
      border-radius: 12px;
      border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));

      .code-item {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 9px 12px;
        background: var(--ios-card-solid, #ffffff);
        border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.08));
        border-radius: 9px;
        margin-bottom: 8px;

        &:last-child {
          margin-bottom: 0;
        }

        .code-index {
          color: var(--ios-label-quaternary, #8e8e93);
          font-weight: 600;
          min-width: 28px;
          font-variant-numeric: tabular-nums;
        }

        .code-value {
          flex: 1;
          min-width: 0;
          font-family: var(--ios-font-mono);
          font-variant-numeric: tabular-nums;
          font-size: 12.5px;
          color: var(--ios-blue, #007aff);
          font-weight: 600;
          word-break: break-all;
        }

        .code-copy-icon {
          cursor: pointer;
          color: var(--ios-label-tertiary, #6e6e73);
          font-size: 15px;
          flex-shrink: 0;

          &:hover {
            color: var(--ios-blue, #007aff);
          }

          &.copy-success {
            color: var(--ios-green, #248a3d);
          }
        }
      }
    }

    .codes-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 14px;
      justify-content: center;

      button.copy-all-success {
        background: var(--ios-green-dot, #34c759);
        border-color: var(--ios-green-dot, #34c759);
        color: #ffffff;
      }
    }
  }

  .preview-content {
    .preview-item {
      display: flex;
      align-items: flex-start;
      gap: 12px;
      padding: 13px 0;
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));

      &:last-child {
        border-bottom: none;
      }

      .preview-label {
        width: 88px;
        flex-shrink: 0;
        color: var(--ios-label-tertiary, #6e6e73);
        font-weight: 500;
        font-size: 13px;
      }

      .preview-value {
        flex: 1;
        min-width: 0;
        color: var(--ios-label-primary, #1c1c1e);
        font-variant-numeric: tabular-nums;
        word-break: break-word;

        &.code-preview {
          font-family: var(--ios-font-mono);
          font-size: 13.5px;
          color: var(--ios-blue, #007aff);
          font-weight: 600;
          display: flex;
          align-items: center;
          flex-wrap: wrap;
          gap: 8px;
          word-break: break-all;

          .preview-copy-icon {
            cursor: pointer;
            color: var(--ios-label-tertiary, #6e6e73);

            &:hover {
              color: var(--ios-blue, #007aff);
            }
          }
        }

        &.amount-preview {
          font-size: 18px;
          font-weight: 700;
          color: var(--ios-green, #248a3d);
          display: flex;
          align-items: baseline;

          .currency-symbol {
            font-size: 13px;
            margin-right: 2px;
          }
        }
      }
    }
  }

  .slide-fade-enter-active,
  .slide-fade-leave-active {
    transition: opacity 0.25s ease, transform 0.25s ease;
  }

  .slide-fade-enter {
    transform: translateY(-8px);
    opacity: 0;
  }

  .slide-fade-leave-to {
    transform: translateY(8px);
    opacity: 0;
  }
}

@media (max-width: 768px) {
  .redemption-manage {
    .page-header {
      align-items: flex-start;

      .header-content .page-title {
        font-size: 20px;
      }

      .header-actions {
        width: 100%;
        gap: 8px;

        .action-btn {
          flex: 1 1 calc(50% - 4px);
          min-width: 120px;
        }
      }
    }

    .stats-container {
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;

      .stat-card {
        border-radius: 14px;
        padding: 12px;
        gap: 10px;

        .stat-icon {
          width: 38px;
          height: 38px;
          border-radius: 10px;
          font-size: 18px;
        }

        .stat-content .stat-value {
          font-size: 18px;
        }

        .stat-content .stat-label {
          font-size: 12px;
        }
      }
    }

    .filter-card {
      border-radius: 16px;

      .filter-form {
        align-items: stretch;

        /deep/ .ant-form-item {
          display: flex;
          width: 100%;
        }

        /deep/ .ant-form-item-control-wrapper {
          flex: 1 1 auto;
          min-width: 0;
        }
      }

      .filter-select,
      .search-btn {
        width: 100%;
      }
    }

    .table-card {
      border-radius: 16px;
    }

    .preview-content .preview-item {
      padding: 11px 0;

      .preview-label {
        width: 72px;
      }
    }
  }
}
</style>

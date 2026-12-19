<template>
  <div class="subscription-manage">
    <a-card :bordered="false" class="header-card">
      <h2 class="page-title">套餐管理</h2>
      <p class="page-desc">支持模板化套餐发放、历史套餐兼容开通，以及每日限额套餐管理。</p>
    </a-card>

    <a-card :bordered="false">
      <a-tabs default-active-key="plans">
        <a-tab-pane key="plans" tab="套餐模板">
          <div class="toolbar">
            <a-button type="primary" @click="openPlanModal()">
              <a-icon type="plus" />
              新建模板
            </a-button>
            <a-button @click="fetchPlans">
              <a-icon type="reload" />
              刷新
            </a-button>
          </div>

          <a-table
            :columns="planColumns"
            :data-source="planList"
            row-key="id"
            :pagination="false"
            :loading="planLoading"
            :scroll="{ x: 1380 }"
          >
            <template slot="plan_kind" slot-scope="text, record">
              <a-tag :color="record.plan_kind === 'daily_quota' ? 'blue' : 'purple'">
                {{ record.plan_kind === 'daily_quota' ? '每日限额' : '每日限额（历史兼容）' }}
              </a-tag>
            </template>

            <template slot="duration" slot-scope="text, record">
              {{ record.duration_days }} 天
            </template>

            <template slot="quota" slot-scope="text, record">
              <span>{{ formatTemplateQuota(record) }}</span>
            </template>

            <template slot="price" slot-scope="text, record">
              <div class="sub-text">
                <div>售价：￥{{ formatMoney(record.sale_price_cny) }}</div>
                <div>拿货：￥{{ formatMoney(record.agent_cost_price_cny) }}</div>
              </div>
            </template>

            <template slot="online_sale" slot-scope="text, record">
              <div>
                <a-badge :status="record.online_sale_enabled ? 'processing' : 'default'" :text="record.online_sale_enabled ? '可购买' : '未上架'" />
                <div v-if="record.online_sale_enabled" class="sub-text">返现 ￥{{ formatMoney(record.agent_rebate_cny_preview) }}</div>
              </div>
            </template>

            <template slot="status" slot-scope="text">
              <a-badge :status="text === 'active' ? 'success' : 'default'" :text="text === 'active' ? '启用' : '停用'" />
            </template>

            <template slot="actions" slot-scope="text, record">
              <a-button type="link" size="small" @click="openPlanModal(record)">
                编辑
              </a-button>
            </template>
          </a-table>
        </a-tab-pane>

        <a-tab-pane key="grant" tab="发放套餐">
          <div class="grant-layout">
            <a-card title="模板发放" :bordered="false" class="grant-card">
              <a-form layout="vertical">
                <a-form-item label="选择用户">
                  <a-select
                    class="user-picker-select"
                    v-model="grantForm.user_id"
                    showSearch
                    allowClear
                    placeholder="输入用户ID或用户名搜索终端用户"
                    dropdownClassName="subscription-user-select-dropdown"
                    :getPopupContainer="getUserSelectPopupContainer"
                    :filterOption="false"
                    :notFoundContent="userSearchLoading ? '搜索中...' : '暂无匹配用户'"
                    @search="handleUserSearch"
                    @focus="handleUserSearchFocus"
                  >
                    <a-select-option v-for="user in userOptions" :key="user.id" :value="user.id">
                      <span class="user-option-pill">
                        <span class="user-option-id">ID:{{ user.id }}</span>
                        <span class="user-option-divider">|</span>
                        <span class="user-option-name">用户名:{{ user.username }}</span>
                      </span>
                    </a-select-option>
                  </a-select>
                </a-form-item>
                <a-form-item label="套餐模板">
                  <a-select v-model="grantForm.plan_id" placeholder="请选择套餐模板">
                    <a-select-option v-for="plan in activePlans" :key="plan.id" :value="plan.id">
                      {{ plan.plan_name }} / {{ plan.duration_days }} 天
                    </a-select-option>
                  </a-select>
                </a-form-item>
                <a-form-item label="生效方式">
                  <a-radio-group v-model="grantForm.activation_mode">
                    <a-radio-button value="append">顺延</a-radio-button>
                    <a-radio-button value="override">覆盖</a-radio-button>
                  </a-radio-group>
                </a-form-item>
                <a-button type="primary" :loading="grantLoading" @click="handleGrantPlan">
                  发放模板套餐
                </a-button>
              </a-form>
            </a-card>

            <a-card title="历史套餐兼容开通（每日 100 美元）" :bordered="false" class="grant-card">
              <a-form layout="vertical">
                <a-form-item label="选择用户">
                  <a-select
                    class="user-picker-select"
                    v-model="legacyForm.user_id"
                    showSearch
                    allowClear
                    placeholder="输入用户ID或用户名搜索终端用户"
                    dropdownClassName="subscription-user-select-dropdown"
                    :getPopupContainer="getUserSelectPopupContainer"
                    :filterOption="false"
                    :notFoundContent="userSearchLoading ? '搜索中...' : '暂无匹配用户'"
                    @search="handleUserSearch"
                    @focus="handleUserSearchFocus"
                  >
                    <a-select-option v-for="user in userOptions" :key="user.id" :value="user.id">
                      <span class="user-option-pill">
                        <span class="user-option-id">ID:{{ user.id }}</span>
                        <span class="user-option-divider">|</span>
                        <span class="user-option-name">用户名:{{ user.username }}</span>
                      </span>
                    </a-select-option>
                  </a-select>
                </a-form-item>
                <a-form-item label="套餐类型">
                  <a-select v-model="legacyForm.plan_type" @change="handleLegacyTypeChange">
                    <a-select-option value="daily">日卡</a-select-option>
                    <a-select-option value="weekly">周卡</a-select-option>
                    <a-select-option value="monthly">月卡</a-select-option>
                    <a-select-option value="custom">自定义</a-select-option>
                  </a-select>
                </a-form-item>
                <a-form-item label="时长（天）">
                  <a-input-number v-model="legacyForm.duration_days" :min="1" :max="3650" style="width: 100%" />
                </a-form-item>
                <a-button type="primary" :loading="legacyLoading" @click="handleLegacyActivate">
                  开通历史套餐兼容额度
                </a-button>
              </a-form>
            </a-card>
          </div>
        </a-tab-pane>

        <a-tab-pane key="active-users" tab="套餐用户">
          <div class="toolbar">
            <a-input-search
              v-model="activeUserFilters.keyword"
              placeholder="输入用户ID、用户名或邮箱"
              enter-button="查询"
              allowClear
              class="toolbar-search"
              @search="handleActiveUserSearch"
              @change="handleActiveUserKeywordChange"
            />
            <a-select
              v-model="activeUserFilters.sort_order"
              class="toolbar-select-md"
              @change="handleActiveUserFilterChange"
            >
              <a-select-option value="asc">快到期优先</a-select-option>
              <a-select-option value="desc">剩余最多优先</a-select-option>
            </a-select>
            <a-select
              v-model="activeUserFilters.expires_within_days"
              placeholder="到期筛选"
              class="toolbar-select-sm"
              allowClear
              @change="handleActiveUserFilterChange"
            >
              <a-select-option :value="3">3 天内到期</a-select-option>
              <a-select-option :value="7">7 天内到期</a-select-option>
              <a-select-option :value="15">15 天内到期</a-select-option>
            </a-select>
            <a-button @click="fetchActiveUsers">
              <a-icon type="reload" />
              刷新
            </a-button>
            <a-button @click="handleResetActiveUserFilters">
              重置
            </a-button>
          </div>

          <a-table
            :columns="activeUserColumns"
            :data-source="activeUserList"
            :loading="activeUserLoading"
            :pagination="activeUserPagination"
            :scroll="{ x: 1360 }"
            @change="handleActiveUserTableChange"
            row-key="id"
          >
            <template slot="active_user_info" slot-scope="text, record">
              <div>
                <div><strong>{{ record.username }}</strong></div>
                <div class="sub-text">ID: {{ record.user_id }}</div>
                <div class="sub-text">{{ record.email }}</div>
              </div>
            </template>

            <template slot="active_plan_info" slot-scope="text, record">
              <div>
                <a-tag :color="record.plan_kind === 'daily_quota' ? 'blue' : 'purple'">
                  {{ record.plan_kind === 'daily_quota' ? '每日限额' : '每日限额（历史兼容）' }}
                </a-tag>
                <div class="sub-title">{{ record.plan_name }}</div>
                <div class="sub-text">{{ formatPlanQuota(record) }}</div>
              </div>
            </template>

            <template slot="active_remaining" slot-scope="text, record">
              <div>
                <a-tag :color="getRemainingTagColor(record.remaining_days)">
                  {{ formatRemainingTime(record) }}
                </a-tag>
                <div class="sub-text">结束：{{ formatDate(record.end_time) }}</div>
              </div>
            </template>

            <template slot="active_time_range" slot-scope="text, record">
              <div class="sub-text">
                <div>开始：{{ formatDate(record.start_time) }}</div>
                <div>结束：{{ formatDate(record.end_time) }}</div>
              </div>
            </template>

            <template slot="active_cycle" slot-scope="text, record">
              <div v-if="record.current_cycle" class="sub-text">
                <div>已用 {{ formatCycle(record.current_cycle.used_amount, record.current_cycle.quota_metric || record.quota_metric) }}</div>
                <div>剩余 {{ formatCycle(record.current_cycle.remaining_amount, record.current_cycle.quota_metric || record.quota_metric) }}</div>
              </div>
              <span v-else>-</span>
            </template>

            <template slot="active_bonus" slot-scope="text, record">
              <div v-if="record.bonus_grants && record.bonus_grants.length" class="bonus-summary-cell">
                <div v-for="grant in record.bonus_grants" :key="grant.grant_id" class="bonus-summary-item">
                  <div>已用 ${{ Number(grant.used_amount_usd || 0).toFixed(6) }} · 剩余 ${{ Number(grant.remaining_amount_usd || 0).toFixed(6) }} / 日 ${{ Number(grant.daily_quota_usd || 0).toFixed(6) }}</div>
                  <div class="sub-text">模型：{{ formatBonusModels(grant) }}</div>
                </div>
              </div>
              <span v-else>-</span>
            </template>

            <template slot="active_actions" slot-scope="text, record">
              <div class="action-group-wrap">
                <a-button type="link" size="small" @click="openUsageModal(record)">
                  查看使用情况
                </a-button>
                <a-button type="link" size="small" @click="openBonusModal(record)">
                  赠送额外套餐
                </a-button>
                <a-button type="link" size="small" @click="openBonusManageModal(record)">
                  管理赠送
                </a-button>
              </div>
            </template>
          </a-table>
        </a-tab-pane>

        <a-tab-pane key="records" tab="套餐记录">
          <div class="toolbar">
            <a-input-search
              v-model="filters.keyword"
              placeholder="输入用户ID、用户名或邮箱"
              enter-button="查询"
              allowClear
              class="toolbar-search"
              @search="handleSearch"
              @change="handleKeywordChange"
            />
            <a-select
              v-model="filters.status"
              placeholder="状态筛选"
              class="toolbar-select-xs"
              allowClear
              @change="handleFilterChange"
            >
              <a-select-option value="active">生效中</a-select-option>
              <a-select-option value="expired">已过期</a-select-option>
              <a-select-option value="cancelled">已取消</a-select-option>
            </a-select>
            <a-button @click="fetchList">
              <a-icon type="reload" />
              刷新
            </a-button>
            <a-button @click="handleResetFilters">
              重置
            </a-button>
          </div>

          <a-table
            :columns="columns"
            :data-source="list"
            :loading="loading"
            :pagination="pagination"
            :scroll="{ x: 1290 }"
            @change="handleTableChange"
            row-key="id"
          >
            <template slot="user_info" slot-scope="text, record">
              <div>
                <div><strong>{{ record.username }}</strong></div>
                <div class="sub-text">ID: {{ record.user_id }}</div>
              </div>
            </template>

            <template slot="plan_info" slot-scope="text, record">
              <div>
                <a-tag :color="record.plan_kind === 'daily_quota' ? 'blue' : 'purple'">
                  {{ record.plan_kind === 'daily_quota' ? '每日限额' : '每日限额（历史兼容）' }}
                </a-tag>
                <div class="sub-title">{{ record.plan_name }}</div>
                <div class="sub-text">{{ formatPlanQuota(record) }}</div>
              </div>
            </template>

            <template slot="subscription_source" slot-scope="text, record">
              <div>
                <a-tag :color="getSubscriptionSourceColor(record.subscription_source)">
                  {{ record.subscription_source_text || '历史记录' }}
                </a-tag>
                <div v-if="record.source_order_no" class="sub-text">{{ record.source_order_no }}</div>
                <div v-else-if="record.source_operator_name" class="sub-text">{{ record.source_operator_name }}</div>
              </div>
            </template>

            <template slot="time_range" slot-scope="text, record">
              <div class="sub-text">
                <div>开始：{{ formatDate(record.start_time) }}</div>
                <div>结束：{{ formatDate(record.end_time) }}</div>
              </div>
            </template>

            <template slot="status" slot-scope="text">
              <a-badge :status="getStatusBadge(text)" :text="getStatusText(text)" />
            </template>

            <template slot="cycle" slot-scope="text, record">
              <div v-if="record.current_cycle" class="sub-text">
                <div>{{ record.current_cycle.cycle_date }}</div>
                <div>已用 {{ formatCycle(record.current_cycle.used_amount, record.current_cycle.quota_metric || record.quota_metric) }}</div>
                <div>剩余 {{ formatCycle(record.current_cycle.remaining_amount, record.current_cycle.quota_metric || record.quota_metric) }}</div>
              </div>
              <span v-else>-</span>
            </template>

            <template slot="actions" slot-scope="text, record">
              <div class="action-group">
                <a-button type="link" size="small" @click="openUsageModal(record)">
                  查看使用情况
                </a-button>
                <a-button
                  v-if="record.status === 'active'"
                  type="link"
                  size="small"
                  @click="handleCancel(record)"
                >
                  取消套餐
                </a-button>
              </div>
            </template>
          </a-table>
        </a-tab-pane>
      </a-tabs>
    </a-card>

    <a-modal
      :title="editingPlanId ? '编辑套餐模板' : '新建套餐模板'"
      :visible="planModalVisible"
      :confirm-loading="planSaving"
      @ok="handleSavePlan"
      @cancel="planModalVisible = false"
      :width="560"
    >
      <a-form layout="vertical">
        <a-form-item label="套餐编码">
          <a-input v-model="planForm.plan_code" placeholder="如 daily-20m-token" />
        </a-form-item>
        <a-form-item label="套餐名称">
          <a-input v-model="planForm.plan_name" placeholder="如 日度畅享包 2000 万" />
        </a-form-item>
        <a-row :gutter="12">
          <a-col :xs="24" :sm="12">
            <a-form-item label="套餐模式">
              <a-select v-model="planForm.plan_kind">
                <a-select-option value="unlimited" :disabled="!editingPlanId">每日限额（历史兼容值）</a-select-option>
                <a-select-option value="daily_quota">每日限额</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
          <a-col :xs="24" :sm="12">
            <a-form-item label="时长模式">
              <a-select v-model="planForm.duration_mode">
                <a-select-option value="day">日卡</a-select-option>
                <a-select-option value="month">月卡</a-select-option>
                <a-select-option value="custom">自定义</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="12">
          <a-col :xs="24" :sm="8">
            <a-form-item label="时长（天）">
              <a-input-number v-model="planForm.duration_days" :min="1" :max="3650" style="width: 100%" />
            </a-form-item>
          </a-col>
          <a-col :xs="24" :sm="8">
            <a-form-item label="排序值（小靠前）">
              <a-input-number v-model="planForm.sort_order" :min="0" :max="999999" style="width: 100%" />
            </a-form-item>
          </a-col>
          <a-col :xs="24" :sm="8">
            <a-form-item label="状态">
              <a-select v-model="planForm.status">
                <a-select-option value="active">启用</a-select-option>
                <a-select-option value="inactive">停用</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
        </a-row>
        <template v-if="planForm.plan_kind === 'daily_quota'">
          <a-row :gutter="12">
            <a-col :xs="24" :sm="12">
              <a-form-item label="限额口径">
                <a-select v-model="planForm.quota_metric">
                  <a-select-option value="total_tokens">Token/天</a-select-option>
                  <a-select-option value="cost_usd">美元/天</a-select-option>
                </a-select>
              </a-form-item>
            </a-col>
            <a-col :xs="24" :sm="12">
              <a-form-item label="每日额度值">
                <a-input-number v-model="planForm.quota_value" :min="0" style="width: 100%" />
              </a-form-item>
            </a-col>
          </a-row>
        </template>
        <a-form-item label="适用模型范围">
          <a-radio-group v-model="planForm.model_scope">
            <a-radio value="all_models">全部模型</a-radio>
            <a-radio value="selected_series">指定系列</a-radio>
            <a-radio value="selected_models">指定模型</a-radio>
          </a-radio-group>
          <a-select
            v-if="planForm.model_scope === 'selected_series'"
            v-model="planForm.model_series"
            mode="multiple"
            placeholder="选择模型系列"
            style="width: 100%; margin-top: 8px"
          >
            <a-select-option v-for="item in modelSeriesOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
          </a-select>
          <a-select
            v-if="planForm.model_scope === 'selected_models'"
            v-model="planForm.allowed_model_ids"
            mode="multiple"
            showSearch
            optionFilterProp="children"
            placeholder="选择可抵扣额度的模型"
            style="width: 100%; margin-top: 8px"
          >
            <a-select-option v-for="item in modelOptions" :key="item.id" :value="item.id">{{ item.model_name }}</a-select-option>
          </a-select>
          <div v-if="planForm.model_scope === 'selected_series'" class="form-tip">多个系列共享同一份每日额度，不会分别获得额度。</div>
          <div v-if="planForm.model_scope === 'selected_models'" class="form-tip">仅勾选的模型走该套餐额度，其它模型按余额计费并记账。已开通用户以开通时的模型名单为准。</div>
        </a-form-item>
        <a-row :gutter="12">
          <a-col :xs="24" :sm="8">
            <a-form-item label="用户售价（元）">
              <a-input-number v-model="planForm.sale_price_cny" :min="0" :precision="2" style="width: 100%" />
            </a-form-item>
          </a-col>
          <a-col :xs="24" :sm="8">
            <a-form-item label="代理拿货价（元）">
              <a-input-number v-model="planForm.agent_cost_price_cny" :min="0" :precision="2" style="width: 100%" />
            </a-form-item>
          </a-col>
          <a-col :xs="24" :sm="8">
            <a-form-item label="前台购买">
              <a-switch v-model="planForm.online_sale_enabled" :checked-value="1" :un-checked-value="0" checked-children="开启" un-checked-children="关闭" />
            </a-form-item>
          </a-col>
        </a-row>
        <div class="price-preview">
          代理用户购买后待返现金额：￥{{ formatMoney(planAgentRebatePreview) }}
        </div>
        <a-form-item label="描述">
          <a-input v-model="planForm.description" />
        </a-form-item>
      </a-form>
    </a-modal>

    <a-modal
      v-model="usageModalVisible"
      title="套餐使用情况"
      :width="980"
      :footer="null"
      destroyOnClose
    >
      <a-spin :spinning="usageLoading">
        <div v-if="selectedSubscription" class="usage-modal-content">
          <a-descriptions :column="{ xs: 1, sm: 2 }" bordered size="small" class="usage-descriptions">
            <a-descriptions-item label="用户">
              {{ selectedSubscription.username }} (ID: {{ selectedSubscription.user_id }})
            </a-descriptions-item>
            <a-descriptions-item label="套餐">
              {{ selectedSubscription.plan_name }}
            </a-descriptions-item>
            <a-descriptions-item label="状态">
              {{ getStatusText(selectedSubscription.status) }}
            </a-descriptions-item>
            <a-descriptions-item label="时间范围">
              {{ formatDate(selectedSubscription.start_time) }} 至 {{ formatDate(selectedSubscription.end_time) }}
            </a-descriptions-item>
          </a-descriptions>

          <a-row :gutter="16" class="usage-stat-row">
            <a-col :xs="24" :sm="8">
              <div class="usage-stat-card usage-stat-card--request">
                <div class="usage-stat-label">请求数</div>
                <div class="usage-stat-value">{{ formatNumber(usageSummary.request_count) }}</div>
              </div>
            </a-col>
            <a-col :xs="24" :sm="8">
              <div class="usage-stat-card usage-stat-card--token">
                <div class="usage-stat-label">总 Token</div>
                <div class="usage-stat-value">{{ formatNumber(usageSummary.total_tokens) }}</div>
              </div>
            </a-col>
            <a-col :xs="24" :sm="8">
              <div class="usage-stat-card usage-stat-card--cost">
                <div class="usage-stat-label">理论金额</div>
                <div class="usage-stat-value">{{ formatCost(usageSummary.total_cost, 6) }}</div>
              </div>
            </a-col>
          </a-row>

          <a-table
            :columns="usageColumns"
            :data-source="usageRecords"
            :pagination="usagePagination"
            :loading="usageLoading"
            @change="handleUsageTableChange"
            row-key="id"
            size="middle"
            :scroll="{ x: 900 }"
          >
            <template slot="usage_model_name" slot-scope="text">
              <a-tag class="usage-model-tag">{{ text || '-' }}</a-tag>
            </template>

            <template slot="usage_token" slot-scope="text, record">
              <div class="usage-token-cell">
                <span>计费 {{ formatNumber(record.total_tokens) }}</span>
                <span>原始 {{ formatNumber(record.raw_total_tokens || record.total_tokens) }}</span>
              </div>
            </template>

            <template slot="usage_quota" slot-scope="text, record">
              <span v-if="record.quota_metric">{{ formatCycle(record.quota_consumed_amount, record.quota_metric) }}</span>
              <span v-else>-</span>
            </template>

            <template slot="usage_total_cost" slot-scope="text">
              <span class="usage-cost-text">{{ formatCost(text, 6) }}</span>
            </template>

            <template slot="usage_created_at" slot-scope="text">
              {{ formatDate(text) }}
            </template>
          </a-table>
        </div>
      </a-spin>
    </a-modal>
    <a-modal v-model="bonusModalVisible" title="赠送额外套餐额度" :confirm-loading="bonusSaving" @ok="saveBonusGrant">
      <a-form layout="vertical">
        <a-form-item label="赠送时长">
          <a-radio-group v-model="bonusForm.duration_mode">
            <a-radio value="fixed_days">固定天数</a-radio>
            <a-radio value="subscription_end">跟随套餐到期</a-radio>
          </a-radio-group>
        </a-form-item>
        <a-form-item v-if="bonusForm.duration_mode === 'fixed_days'" label="赠送天数">
          <a-input-number v-model="bonusForm.duration_days" :min="1" :max="3650" style="width:100%" />
        </a-form-item>
        <a-form-item label="每日赠送额度（美元）">
          <a-input-number v-model="bonusForm.daily_quota_usd" :min="0.000001" :precision="6" style="width:100%" />
        </a-form-item>
        <a-form-item label="适用模型系列">
          <a-select
            v-model="bonusForm.model_series"
            mode="multiple"
            allowClear
            placeholder="留空表示全部已标记为赠送模型的系列"
            style="width:100%"
          >
            <a-select-option v-for="item in modelSeriesOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
          </a-select>
          <div class="form-tip">仅所选系列模型可抵扣赠送额度；留空时适用于全部已开启“赠送模型”的模型。</div>
        </a-form-item>
      </a-form>
    </a-modal>
    <a-modal
      v-model="bonusManageModalVisible"
      title="管理额外赠送套餐"
      :footer="null"
      width="760px"
    >
      <a-spin :spinning="bonusManageLoading">
        <a-alert
          v-if="bonusManageRecord"
          type="info"
          show-icon
          :message="`用户 ${bonusManageRecord.username || bonusManageRecord.user_id} 的赠送批次`"
          description="此处仅操作额外赠送额度，不会取消或修改用户的正常套餐。"
          style="margin-bottom: 16px"
        />
        <a-empty v-if="!bonusManageGrants.length" description="暂无赠送批次" />
        <div v-else class="bonus-manage-list">
          <div v-for="grant in bonusManageGrants" :key="grant.id" class="bonus-manage-item">
            <div class="bonus-manage-main">
              <div><strong>批次 #{{ grant.id }}</strong> · {{ formatBonusModels(grant) }}</div>
              <div class="sub-text">
                每日 ${{ Number(grant.daily_quota_usd || 0).toFixed(6) }} · {{ formatBonusGrantStatus(grant.status) }}
              </div>
              <div class="sub-text">有效期：{{ formatDate(grant.start_time) }} 至 {{ formatDate(grant.end_time) }}</div>
            </div>
            <a-popconfirm
              v-if="grant.status === 'active'"
              title="确认取消该赠送批次？正常套餐不会受到影响。"
              ok-text="取消赠送"
              cancel-text="返回"
              @confirm="cancelBonusGrantBatch(grant)"
            >
              <a-button type="danger" size="small" :loading="bonusCancellingId === grant.id">取消赠送</a-button>
            </a-popconfirm>
          </div>
        </div>
      </a-spin>
    </a-modal>
  </div>
</template>

<script>
import {
  activatePlanSubscription,
  activateSubscription,
  cancelSubscription,
  createSubscriptionPlan,
  getSubscriptionUsageDetail,
  listActiveSubscriptionUsers,
  listAllSubscriptions,
  listSubscriptionPlans,
  updateSubscriptionPlan,
  createBonusGrant,
  listBonusGrants,
  cancelBonusGrant
} from '@/api/subscription'
import { getUser, listUsers } from '@/api/user'
import { listModels } from '@/api/model'
import { formatBeijingTime as formatDate } from '@/utils'
import { MODEL_SERIES_OPTIONS, getModelSeriesLabel } from '@/constants/modelSeries'

const defaultUsageSummary = () => ({
  request_count: 0,
  input_tokens: 0,
  output_tokens: 0,
  total_tokens: 0,
  total_cost: 0
})

const defaultPlanForm = () => ({
  plan_code: '',
  plan_name: '',
  plan_kind: 'daily_quota',
  duration_mode: 'day',
  duration_days: 1,
  quota_metric: 'total_tokens',
  quota_value: 10000000,
  sort_order: 0,
  status: 'active',
  sale_price_cny: 0,
  agent_cost_price_cny: 0,
  online_sale_enabled: 0,
  description: '',
  model_scope: 'all_models',
  model_series: [],
  allowed_model_ids: []
})

export default {
  name: 'SubscriptionManage',
  data() {
    return {
      planLoading: false,
      planSaving: false,
      planList: [],
      planModalVisible: false,
      editingPlanId: null,
      planForm: defaultPlanForm(),
      modelSeriesOptions: MODEL_SERIES_OPTIONS,
      modelOptions: [],
      grantLoading: false,
      legacyLoading: false,
      userSearchLoading: false,
      userSearchTimer: null,
      userOptions: [],
      grantForm: {
        user_id: null,
        plan_id: null,
        activation_mode: 'append'
      },
      legacyForm: {
        user_id: null,
        plan_type: 'monthly',
        duration_days: 30
      },
      filters: {
        status: undefined,
        keyword: ''
      },
      activeUserFilters: {
        keyword: '',
        sort_order: 'asc',
        expires_within_days: undefined
      },
      list: [],
      loading: false,
      activeUserList: [],
      activeUserLoading: false,
      usageModalVisible: false,
      bonusModalVisible: false,
      bonusSaving: false,
      bonusForm: { user_id: null, source_subscription_id: null, grant_request_id: '', duration_mode: 'fixed_days', duration_days: 10, daily_quota_usd: 100, model_series: [] },
      bonusManageModalVisible: false,
      bonusManageLoading: false,
      bonusManageRecord: null,
      bonusManageGrants: [],
      bonusCancellingId: null,
      usageLoading: false,
      selectedSubscription: null,
      usageSummary: defaultUsageSummary(),
      usageRecords: [],
      pagination: {
        current: 1,
        pageSize: 20,
        total: 0,
        showSizeChanger: true,
        showQuickJumper: true,
        showTotal: total => `共 ${total} 条记录`
      },
      activeUserPagination: {
        current: 1,
        pageSize: 20,
        total: 0,
        showSizeChanger: true,
        showQuickJumper: true,
        showTotal: total => `共 ${total} 个套餐用户`
      },
      usagePagination: {
        current: 1,
        pageSize: 10,
        total: 0,
        showSizeChanger: true,
        showQuickJumper: true,
        showTotal: total => `共 ${total} 条记录`
      },
      planColumns: [
        { title: '套餐名称', dataIndex: 'plan_name', key: 'plan_name', width: 180 },
        { title: '套餐编码', dataIndex: 'plan_code', key: 'plan_code', width: 180 },
        { title: '模式', key: 'plan_kind', width: 120, scopedSlots: { customRender: 'plan_kind' } },
        { title: '时长', key: 'duration', width: 100, scopedSlots: { customRender: 'duration' } },
        { title: '额度', key: 'quota', width: 220, scopedSlots: { customRender: 'quota' } },
        { title: '价格', key: 'price', width: 150, scopedSlots: { customRender: 'price' } },
        { title: '前台购买', key: 'online_sale', width: 140, scopedSlots: { customRender: 'online_sale' } },
        { title: '排序', dataIndex: 'sort_order', key: 'sort_order', width: 90 },
        { title: '状态', dataIndex: 'status', key: 'status', width: 100, scopedSlots: { customRender: 'status' } },
        { title: '操作', key: 'actions', width: 100, scopedSlots: { customRender: 'actions' } }
      ],
      columns: [
        { title: '用户信息', key: 'user_info', width: 150, scopedSlots: { customRender: 'user_info' } },
        { title: '套餐信息', key: 'plan_info', width: 190, scopedSlots: { customRender: 'plan_info' } },
        { title: '套餐来源', key: 'subscription_source', width: 150, scopedSlots: { customRender: 'subscription_source' } },
        { title: '时间范围', key: 'time_range', width: 220, scopedSlots: { customRender: 'time_range' } },
        { title: '状态', dataIndex: 'status', key: 'status', width: 100, scopedSlots: { customRender: 'status' } },
        { title: '当前周期', key: 'cycle', width: 180, scopedSlots: { customRender: 'cycle' } },
        { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 180, customRender: text => formatDate(text) },
        { title: '操作', key: 'actions', width: 120, scopedSlots: { customRender: 'actions' } }
      ],
      activeUserColumns: [
        { title: '用户', key: 'active_user_info', width: 190, scopedSlots: { customRender: 'active_user_info' } },
        { title: '套餐', key: 'active_plan_info', width: 190, scopedSlots: { customRender: 'active_plan_info' } },
        { title: '剩余时长', key: 'active_remaining', width: 180, scopedSlots: { customRender: 'active_remaining' } },
        { title: '有效期', key: 'active_time_range', width: 220, scopedSlots: { customRender: 'active_time_range' } },
        { title: '当前周期', key: 'active_cycle', width: 190, scopedSlots: { customRender: 'active_cycle' } },
        { title: '额外套餐', key: 'active_bonus', width: 260, scopedSlots: { customRender: 'active_bonus' } },
        { title: '操作', key: 'active_actions', width: 130, scopedSlots: { customRender: 'active_actions' } }
      ],
      usageColumns: [
        { title: '模型', dataIndex: 'model_name', key: 'model_name', width: 180, scopedSlots: { customRender: 'usage_model_name' } },
        { title: 'Token', key: 'token_usage', width: 220, scopedSlots: { customRender: 'usage_token' } },
        { title: '套餐累计', key: 'quota_usage', width: 160, scopedSlots: { customRender: 'usage_quota' } },
        { title: '理论金额', dataIndex: 'total_cost', key: 'total_cost', width: 140, scopedSlots: { customRender: 'usage_total_cost' } },
        { title: '调用时间', dataIndex: 'created_at', key: 'created_at', width: 180, scopedSlots: { customRender: 'usage_created_at' } }
      ]
    }
  },
  computed: {
    activePlans() {
      return this.planList.filter(plan => plan.status === 'active')
    },
    planAgentRebatePreview() {
      const sale = Number(this.planForm.sale_price_cny || 0)
      const cost = Number(this.planForm.agent_cost_price_cny || 0)
      return Math.max(sale - cost, 0)
    }
  },
  mounted() {
    if (this.$route.query && this.$route.query.user_id) {
      const userId = Number(this.$route.query.user_id)
      if (userId) {
        this.grantForm.user_id = userId
        this.legacyForm.user_id = userId
        this.ensureUserOption(userId)
      }
    }
    this.fetchPlans()
    this.fetchModelOptions()
    this.fetchActiveUsers()
    this.fetchList()
  },
  methods: {
    formatDate,
    formatNumber(value) {
      return Number(value || 0).toLocaleString('zh-CN')
    },
    formatCost(value, precision = 4) {
      return `$${Number(value || 0).toFixed(precision)}`
    },
    formatMoney(value) {
      return Number(value || 0).toFixed(2)
    },
    formatCycle(value, metric) {
      if (metric === 'cost_usd') {
        return `$${Number(value || 0).toFixed(2)}`
      }
      return `${this.formatNumber(value)} Token`
    },
    getDisplayQuotaMetric(record) {
      if (!record) return null
      return record.resolved_quota_metric || record.quota_metric || ((record.unlimited_daily_token_limit || 0) > 0 ? 'total_tokens' : null)
    },
    getDisplayQuotaValue(record) {
      if (!record) return 0
      if (record.resolved_quota_value !== undefined && record.resolved_quota_value !== null) {
        return record.resolved_quota_value
      }
      if (record.quota_value !== undefined && record.quota_value !== null && record.quota_value !== 0) {
        return record.quota_value
      }
      return record.unlimited_daily_token_limit || 0
    },
    formatPlanQuota(record) {
      const metric = this.getDisplayQuotaMetric(record)
      const value = this.getDisplayQuotaValue(record)
      if (metric === 'cost_usd') {
        return `$${Number(value || 0).toFixed(2)}/天`
      }
      return `${this.formatNumber(value)} Token/天`
    },
    formatTemplateQuota(record) {
      if (record.plan_kind === 'unlimited') {
        return this.formatPlanQuota(record)
      }
      const metric = record.quota_metric || record.resolved_quota_metric
      const value = record.quota_value !== undefined && record.quota_value !== null
        ? record.quota_value
        : record.resolved_quota_value
      if (metric === 'cost_usd') {
        return `$${Number(value || 0).toFixed(2)}/天`
      }
      return `${this.formatNumber(value)} Token/天`
    },
    getStatusBadge(status) {
      const map = { active: 'processing', expired: 'default', cancelled: 'error' }
      return map[status] || 'default'
    },
    getStatusText(status) {
      const map = { active: '生效中', expired: '已过期', cancelled: '已取消' }
      return map[status] || status
    },
    getSubscriptionSourceColor(source) {
      const map = {
        online_recharge: 'green',
        agent_grant: 'blue',
        admin_grant: 'purple',
        manual_grant: 'cyan',
        legacy: 'default'
      }
      return map[source] || 'default'
    },
    formatRemainingTime(record) {
      const seconds = Number(record && record.remaining_seconds || 0)
      const days = Number(record && record.remaining_days || 0)
      if (seconds <= 0) return '已到期'
      if (days >= 1) return `剩余 ${days} 天`
      const hours = Math.max(1, Math.ceil(seconds / 3600))
      return `剩余 ${hours} 小时`
    },
    getRemainingTagColor(days) {
      const value = Number(days || 0)
      if (value <= 3) return 'red'
      if (value <= 7) return 'orange'
      if (value <= 15) return 'gold'
      return 'green'
    },
    handleLegacyTypeChange(value) {
      const durationMap = { daily: 1, weekly: 7, monthly: 30, custom: 30 }
      this.legacyForm.duration_days = durationMap[value]
    },
    async fetchUserOptions(keyword = '') {
      this.userSearchLoading = true
      try {
        const res = await listUsers({
          page: 1,
          page_size: 20,
          keyword: keyword || undefined,
          roles: 'user'
        })
        const data = res.data || {}
        this.userOptions = data.list || []
      } finally {
        this.userSearchLoading = false
      }
    },
    handleUserSearch(keyword) {
      if (this.userSearchTimer) {
        clearTimeout(this.userSearchTimer)
      }
      this.userSearchTimer = setTimeout(() => {
        this.fetchUserOptions(keyword)
      }, 250)
    },
    handleUserSearchFocus() {
      if (!this.userOptions.length) {
        this.fetchUserOptions('')
      }
    },
    getUserSelectPopupContainer(triggerNode) {
      return (triggerNode && triggerNode.parentNode) || document.body
    },
    async ensureUserOption(userId) {
      if (!userId) return
      if (this.userOptions.some(item => Number(item.id) === Number(userId))) return
      try {
        const res = await getUser(userId)
        const user = res.data
        if (user && user.role === 'user') {
          this.userOptions = [user, ...this.userOptions.filter(item => Number(item.id) !== Number(user.id))]
        }
      } catch (error) {
        console.error('Failed to preload user option:', error)
      }
    },
    async fetchModelOptions() {
      try {
        const pageSize = 100
        let page = 1
        let total = 0
        const models = []
        do {
          const res = await listModels({ page, page_size: pageSize })
          const data = res.data || {}
          const list = data.list || data.items || []
          models.push(...list)
          total = Number(data.total || models.length)
          page += 1
        } while (models.length < total && page <= 20)
        this.modelOptions = models
      } catch (error) {
        console.error('Failed to load model options:', error)
      }
    },
    async fetchPlans() {
      this.planLoading = true
      try {
        const res = await listSubscriptionPlans({ page: 1, page_size: 100 })
        const data = res.data || {}
        this.planList = data.items || data.list || []
      } finally {
        this.planLoading = false
      }
    },
    openPlanModal(record) {
      this.editingPlanId = record ? record.id : null
      this.planForm = record
        ? {
          plan_code: record.plan_code,
          plan_name: record.plan_name,
          plan_kind: record.plan_kind,
          duration_mode: record.duration_mode,
          duration_days: record.duration_days,
          quota_metric: record.quota_metric || record.resolved_quota_metric || 'total_tokens',
          quota_value: record.quota_value !== undefined && record.quota_value !== null
            ? record.quota_value
            : (record.resolved_quota_value || 0),
          sort_order: record.sort_order || 0,
          status: record.status,
          sale_price_cny: record.sale_price_cny || 0,
          agent_cost_price_cny: record.agent_cost_price_cny || 0,
          online_sale_enabled: Number(record.online_sale_enabled || 0),
          description: record.description,
          model_scope: record.model_scope || (record.model_series && record.model_series.length ? 'selected_series' : 'all_models'),
          model_series: Array.isArray(record.model_series) ? [...record.model_series] : [],
          allowed_model_ids: Array.isArray(record.allowed_model_ids) ? record.allowed_model_ids.map(id => Number(id)) : []
        }
        : defaultPlanForm()
      this.planModalVisible = true
    },
    async handleSavePlan() {
      if (!this.planForm.plan_code || !this.planForm.plan_name) {
        this.$message.warning('请填写套餐编码和名称')
        return
      }
      if (this.planForm.model_scope === 'selected_series' && (!Array.isArray(this.planForm.model_series) || !this.planForm.model_series.length)) {
        this.$message.warning('指定系列套餐至少选择一个模型系列')
        return
      }
      if (this.planForm.model_scope === 'selected_models' && (!Array.isArray(this.planForm.allowed_model_ids) || !this.planForm.allowed_model_ids.length)) {
        this.$message.warning('指定模型套餐至少选择一个模型')
        return
      }
      if (this.planForm.plan_kind === 'daily_quota' && (!this.planForm.quota_value || Number(this.planForm.quota_value) <= 0)) {
        this.$message.warning('请填写有效的每日额度值')
        return
      }
      if (Number(this.planForm.online_sale_enabled || 0) === 1 && Number(this.planForm.sale_price_cny || 0) <= 0) {
        this.$message.warning('开启前台购买时必须设置用户售价')
        return
      }
      if (Number(this.planForm.agent_cost_price_cny || 0) > Number(this.planForm.sale_price_cny || 0)) {
        this.$message.warning('代理拿货价不能高于用户售价')
        return
      }
      this.planSaving = true
      try {
        const payload = {
          ...this.planForm,
          model_series: this.planForm.model_scope === 'selected_series' ? this.planForm.model_series : [],
          allowed_model_ids: this.planForm.model_scope === 'selected_models'
            ? (this.planForm.allowed_model_ids || []).map(id => Number(id))
            : []
        }
        if (this.editingPlanId) {
          await updateSubscriptionPlan(this.editingPlanId, payload)
        } else {
          await createSubscriptionPlan(payload)
        }
        this.$message.success(this.editingPlanId ? '套餐模板更新成功' : '套餐模板创建成功')
        this.planModalVisible = false
        this.fetchPlans()
      } finally {
        this.planSaving = false
      }
    },
    async handleGrantPlan() {
      if (!this.grantForm.user_id || !this.grantForm.plan_id) {
        this.$message.warning('请选择用户并选择套餐模板')
        return
      }
      this.grantLoading = true
      try {
        await activatePlanSubscription(this.grantForm)
        this.$message.success('套餐发放成功')
        this.fetchList()
        this.fetchActiveUsers()
      } finally {
        this.grantLoading = false
      }
    },
    async handleLegacyActivate() {
      if (!this.legacyForm.user_id || !this.legacyForm.duration_days) {
        this.$message.warning('请选择用户并填写套餐时长')
        return
      }
      const planNameMap = {
        daily: '日度无限包',
        weekly: '周度无限包',
        monthly: '月度无限包',
        custom: '自定义无限套餐'
      }
      this.legacyLoading = true
      try {
        await activateSubscription({
          user_id: this.legacyForm.user_id,
          plan_name: planNameMap[this.legacyForm.plan_type],
          plan_type: this.legacyForm.plan_type,
          duration_days: this.legacyForm.duration_days
        })
        this.$message.success('历史套餐兼容额度开通成功')
        this.fetchList()
        this.fetchActiveUsers()
      } finally {
        this.legacyLoading = false
      }
    },
    handleFilterChange() {
      this.pagination.current = 1
      this.fetchList()
    },
    handleSearch() {
      this.pagination.current = 1
      this.fetchList()
    },
    handleKeywordChange(event) {
      if (event && event.target && !event.target.value) {
        this.handleSearch()
      }
    },
    handleResetFilters() {
      this.filters.status = undefined
      this.filters.keyword = ''
      this.pagination.current = 1
      this.fetchList()
    },
    handleActiveUserSearch() {
      this.activeUserPagination.current = 1
      this.fetchActiveUsers()
    },
    handleActiveUserKeywordChange(event) {
      if (event && event.target && !event.target.value) {
        this.handleActiveUserSearch()
      }
    },
    handleActiveUserFilterChange() {
      this.activeUserPagination.current = 1
      this.fetchActiveUsers()
    },
    handleResetActiveUserFilters() {
      this.activeUserFilters.keyword = ''
      this.activeUserFilters.sort_order = 'asc'
      this.activeUserFilters.expires_within_days = undefined
      this.activeUserPagination.current = 1
      this.fetchActiveUsers()
    },
    async fetchActiveUsers() {
      this.activeUserLoading = true
      try {
        const res = await listActiveSubscriptionUsers({
          keyword: this.activeUserFilters.keyword ? this.activeUserFilters.keyword.trim() : undefined,
          sort_order: this.activeUserFilters.sort_order,
          expires_within_days: this.activeUserFilters.expires_within_days,
          page: this.activeUserPagination.current,
          page_size: this.activeUserPagination.pageSize
        })
        const data = res.data || {}
        this.activeUserList = data.items || data.list || []
        this.activeUserPagination.total = data.total || 0
      } finally {
        this.activeUserLoading = false
      }
    },
    async fetchList() {
      this.loading = true
      try {
        const res = await listAllSubscriptions({
          status: this.filters.status,
          keyword: this.filters.keyword ? this.filters.keyword.trim() : undefined,
          page: this.pagination.current,
          page_size: this.pagination.pageSize
        })
        const data = res.data || {}
        this.list = data.items || data.list || []
        this.pagination.total = data.total || 0
      } finally {
        this.loading = false
      }
    },
    async handleCancel(record) {
      this.$confirm({
        title: '确认取消套餐？',
        content: `用户 ${record.username} 将切换为按量计费模式`,
        onOk: async () => {
          await cancelSubscription(record.user_id)
          this.$message.success('套餐已取消')
          this.fetchList()
          this.fetchActiveUsers()
        }
      })
    },
    async openUsageModal(record) {
      this.selectedSubscription = record
      this.usageSummary = { ...defaultUsageSummary(), ...(record.usage_summary || {}) }
      this.usageRecords = []
      this.usagePagination.current = 1
      this.usageModalVisible = true
      await this.fetchUsageDetail()
    },
    openBonusModal(record) {
      this.bonusForm = {
        user_id: record.user_id,
        source_subscription_id: record.id,
        grant_request_id: `admin-${record.user_id}-${Date.now()}`,
        duration_mode: 'fixed_days',
        duration_days: 10,
        daily_quota_usd: 100,
        model_series: []
      }
      this.bonusModalVisible = true
    },
    async saveBonusGrant() {
      if (this.bonusForm.duration_mode === 'fixed_days' && !this.bonusForm.duration_days) {
        this.$message.warning('请输入赠送天数')
        return
      }
      this.bonusSaving = true
      try {
        await createBonusGrant(this.bonusForm)
        this.$message.success('赠送额度创建成功')
        this.bonusModalVisible = false
        await this.fetchActiveUsers()
      } finally {
        this.bonusSaving = false
      }
    },
    async openBonusManageModal(record) {
      this.bonusManageRecord = record
      this.bonusManageGrants = []
      this.bonusManageModalVisible = true
      this.bonusManageLoading = true
      try {
        const res = await listBonusGrants(record.user_id)
        const data = res.data
        this.bonusManageGrants = Array.isArray(data) ? data : (data && (data.items || data.list)) || []
      } finally {
        this.bonusManageLoading = false
      }
    },
    formatBonusGrantStatus(status) {
      const labels = { active: '生效中', cancelled: '已取消', expired: '已过期' }
      return labels[status] || status || '-'
    },
    async cancelBonusGrantBatch(grant) {
      this.bonusCancellingId = grant.id
      try {
        await cancelBonusGrant(grant.id, { reason: '管理员重新发放赠送额度' })
        this.$message.success('赠送批次已取消，正常套餐保持不变')
        const res = await listBonusGrants(this.bonusManageRecord.user_id)
        const data = res.data
        this.bonusManageGrants = Array.isArray(data) ? data : (data && (data.items || data.list)) || []
        await this.fetchActiveUsers()
      } finally {
        this.bonusCancellingId = null
      }
    },
    formatBonusModels(grant) {
      if (!grant) return '-'
      if (grant.model_series && grant.model_series.length) {
        return grant.model_series.map(item => getModelSeriesLabel(item)).join('、')
      }
      const eligible = (grant.eligible_model_series || []).map(item => getModelSeriesLabel(item))
      return eligible.length ? `全部赠送模型（当前：${eligible.join('、')}）` : '暂无已启用赠送模型'
    },
    async fetchUsageDetail() {
      if (!this.selectedSubscription) return
      this.usageLoading = true
      try {
        const res = await getSubscriptionUsageDetail(this.selectedSubscription.id, {
          page: this.usagePagination.current,
          page_size: this.usagePagination.pageSize
        })
        const data = res.data || {}
        this.selectedSubscription = data.subscription || this.selectedSubscription
        this.usageSummary = { ...defaultUsageSummary(), ...(data.summary || {}) }
        this.usageRecords = data.records || []
        this.usagePagination.total = data.total || 0
      } finally {
        this.usageLoading = false
      }
    },
    handleTableChange(pagination) {
      this.pagination.current = pagination.current
      this.pagination.pageSize = pagination.pageSize
      this.fetchList()
    },
    handleActiveUserTableChange(pagination) {
      this.activeUserPagination.current = pagination.current
      this.activeUserPagination.pageSize = pagination.pageSize
      this.fetchActiveUsers()
    },
    handleUsageTableChange(pagination) {
      this.usagePagination.current = pagination.current
      this.usagePagination.pageSize = pagination.pageSize
      this.fetchUsageDetail()
    }
  }
}
</script>

<style lang="less" scoped>
.subscription-manage {
  padding: 0;

  .header-card {
    margin-bottom: 16px;
  }

  .page-title {
    margin: 0 0 4px;
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--ios-label-primary, #1c1c1e);
    line-height: 1.25;
  }

  .page-desc {
    margin-bottom: 0;
    font-size: 13px;
    color: var(--ios-label-tertiary, #6e6e73);
  }

  .toolbar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px 12px;
    margin-bottom: 16px;
  }

  .toolbar-search {
    width: 280px;
    max-width: 100%;
  }

  .toolbar-select-md {
    width: 160px;
  }

  .toolbar-select-sm {
    width: 150px;
  }

  .toolbar-select-xs {
    width: 140px;
  }

  .grant-layout {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(~"min(100%, 320px)", 1fr));
    gap: 16px;
  }

  .grant-card {
    min-width: 0;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    border-radius: 14px;
    box-shadow: none;

    /deep/ .ant-card-head {
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    }
  }

  .price-preview {
    margin: 0 0 16px;
    padding: 9px 12px;
    border-radius: 10px;
    background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
    border: 0.5px solid rgba(52, 199, 89, 0.28);
    color: var(--ios-green, #248a3d);
    font-size: 13px;
    font-variant-numeric: tabular-nums;
  }

  .form-tip {
    margin-top: 6px;
    font-size: 12px;
    line-height: 1.45;
    color: var(--ios-label-tertiary, #6e6e73);
  }

  /deep/ .grant-card .ant-select {
    width: 100%;
  }

  .user-picker-select /deep/ .ant-select-selection-selected-value {
    max-width: calc(100% - 24px);
    margin-top: 3px;
    padding: 2px 10px;
    border-radius: 999px;
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    border: 0.5px solid rgba(0, 122, 255, 0.18);
    color: var(--ios-blue, #007aff);
    font-size: 12px;
    line-height: 20px;
  }

  /deep/ .ant-select-selection__placeholder {
    font-size: 13px;
  }

  /deep/ .ant-select-selection__rendered .user-option-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    max-width: 100%;
    padding: 2px 10px;
    border-radius: 999px;
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    border: 0.5px solid rgba(0, 122, 255, 0.18);
    color: var(--ios-blue, #007aff);
    font-size: 12px;
    line-height: 1.25;
  }

  .user-option-id {
    font-weight: 600;
    color: var(--ios-blue, #007aff);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }

  .user-option-divider {
    color: var(--ios-label-quaternary, #8e8e93);
    font-weight: 500;
  }

  .user-option-name {
    color: var(--ios-label-primary, #1c1c1e);
    white-space: nowrap;
  }

  .sub-text {
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 12px;
    line-height: 1.6;
    font-variant-numeric: tabular-nums;
  }

  .sub-title {
    margin-top: 4px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
  }

  .bonus-summary-cell {
    display: flex;
    flex-direction: column;
    gap: 6px;
    font-variant-numeric: tabular-nums;
  }

  .bonus-summary-item {
    padding: 6px 8px;
    border-radius: 8px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    font-size: 12px;
  }

  .action-group {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
  }

  .action-group-wrap {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 2px;

    /deep/ .ant-btn-link {
      padding-left: 0;
      padding-right: 0;
      height: 24px;
    }
  }

  .usage-stat-row {
    margin: 16px 0;
  }

  .usage-stat-card {
    padding: 14px 16px;
    border-radius: 12px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    margin-bottom: 10px;

    &--request .usage-stat-value {
      color: var(--ios-blue, #007aff);
    }

    &--token .usage-stat-value {
      color: var(--ios-indigo, #5856d6);
    }

    &--cost .usage-stat-value {
      color: var(--ios-orange, #c96a00);
    }
  }

  .usage-stat-label {
    font-size: 12px;
    font-weight: 500;
    color: var(--ios-label-tertiary, #6e6e73);
  }

  .usage-stat-value {
    margin-top: 6px;
    font-size: 24px;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
    line-height: 1.2;
  }

  .usage-token-cell {
    display: flex;
    flex-direction: column;
    gap: 4px;
    font-variant-numeric: tabular-nums;
  }

  .usage-cost-text {
    font-variant-numeric: tabular-nums;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
  }
}

@media (max-width: 768px) {
  .subscription-manage {
    .page-title {
      font-size: 20px;
    }

    .toolbar {
      gap: 8px;

      .toolbar-search,
      .toolbar-select-md,
      .toolbar-select-sm,
      .toolbar-select-xs {
        width: 100%;
      }
    }

    .grant-layout {
      gap: 12px;
    }

    .usage-stat-value {
      font-size: 20px;
    }
  }
}
</style>

<style lang="less">
.subscription-user-select-dropdown {
  .ant-select-dropdown-menu-item {
    padding-top: 8px;
    padding-bottom: 8px;
  }

  .user-option-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    max-width: 100%;
    padding: 3px 10px;
    border-radius: 999px;
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    border: 0.5px solid rgba(0, 122, 255, 0.18);
    color: var(--ios-blue, #007aff);
    font-size: 12px;
    line-height: 1.25;
  }

  .user-option-id {
    font-weight: 600;
    color: var(--ios-blue, #007aff);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }

  .user-option-divider {
    color: var(--ios-label-quaternary, #8e8e93);
    font-weight: 500;
  }

  .user-option-name {
    color: var(--ios-label-primary, #1c1c1e);
    white-space: nowrap;
  }
}

.bonus-manage-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.bonus-manage-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  padding: 14px 16px;
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  border-radius: 12px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
}

.bonus-manage-main {
  min-width: 0;
  line-height: 1.65;
  font-variant-numeric: tabular-nums;
}

@media (max-width: 768px) {
  .bonus-manage-item {
    flex-direction: column;
    align-items: flex-start;
    padding: 12px;
  }
}
</style>

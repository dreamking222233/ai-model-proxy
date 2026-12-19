<template>
  <div class="system-config-page">
    <!-- Page Header -->
    <div class="page-header">
      <div class="header-content">
        <a-icon type="setting" class="header-icon" />
        <div>
          <h2 class="page-title">系统配置</h2>
          <p class="page-subtitle">管理系统运行参数和健康检查配置</p>
        </div>
      </div>
      <a-button @click="fetchList" :loading="loading" class="refresh-btn">
        <a-icon type="reload" :spin="loading" />
        刷新
      </a-button>
    </div>

    <!-- Health Check Config Card -->
    <a-card class="health-check-card" :bordered="false">
      <div slot="title" class="card-title">
        <a-icon type="heart" class="title-icon" />
        健康检查配置
      </div>
      <div slot="extra">
        <a-tag color="green" v-if="!savingConfig">
          <a-icon type="check-circle" />
          已保存
        </a-tag>
        <a-tag color="orange" v-else>
          <a-icon type="loading" />
          保存中
        </a-tag>
      </div>

      <a-row :gutter="16" class="config-row">
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="clock-circle" />
              检查间隔
            </div>
            <a-input-number
              v-model="healthCheckInterval"
              :min="60"
              :max="3600"
              class="config-input"
            >
              <template slot="addonAfter">秒</template>
            </a-input-number>
            <div class="config-hint">
              <a-icon type="bulb" />
              建议: 300秒（5分钟）
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="message" />
              测试消息
            </div>
            <a-input
              v-model="healthCheckMessage"
              placeholder="健康检查时发送的测试消息"
              class="config-input"
            />
            <div class="config-hint">
              <a-icon type="bulb" />
              用于测试模型响应的消息内容
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="dollar" />
              价格倍率
            </div>
            <a-input-number
              v-model="priceMultiplier"
              :min="0.1"
              :max="10"
              :step="0.1"
              :precision="1"
              class="config-input"
            >
              <template slot="addonAfter">倍</template>
            </a-input-number>
            <div class="config-hint">
              <a-icon type="bulb" />
              1.0=原价，2.0=2倍价格
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="code" />
              统一Token倍率
            </div>
            <a-input-number
              v-model="tokenMultiplier"
              :min="0.1"
              :max="10"
              :step="0.1"
              :precision="1"
              class="config-input"
            >
              <template slot="addonAfter">倍</template>
            </a-input-number>
            <div class="config-hint">
              <a-icon type="bulb" />
              对输入、输出、缓存读取 token 统一乘以该倍率，用户端仅看到结果
            </div>
          </div>
        </a-col>
      </a-row>

      <a-row :gutter="16" class="config-row">
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="disconnect" />
              熔断阈值
            </div>
            <a-input-number
              v-model="circuitBreakerThreshold"
              :min="1"
              :max="20"
              class="config-input"
            >
              <template slot="addonAfter">次</template>
            </a-input-number>
            <div class="config-hint">
              <a-icon type="bulb" />
              连续失败多少次后触发熔断
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="gift" />
              推广返利比例
            </div>
            <a-input-number
              v-model="promotionRewardPercent"
              :min="0"
              :max="100"
              :step="1"
              :precision="2"
              class="config-input"
            >
              <template slot="addonAfter">%</template>
            </a-input-number>
            <div class="config-hint">
              <a-icon type="bulb" />
              0 表示关闭推广返利，20 表示返利 20%
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="retweet" />
              上游失败重试次数
            </div>
            <a-input-number
              v-model="maxRetryCount"
              :min="0"
              :max="10"
              class="config-input"
            >
              <template slot="addonAfter">次</template>
            </a-input-number>
            <div class="config-hint">
              <a-icon type="bulb" />
              上游临时失败后自动重试，0 表示不重试
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="reload" />
              熔断恢复时间
            </div>
            <a-input-number
              v-model="circuitBreakerRecovery"
              :min="60"
              :max="3600"
              class="config-input"
            >
              <template slot="addonAfter">秒</template>
            </a-input-number>
            <div class="config-hint">
              <a-icon type="bulb" />
              熔断后多久尝试恢复
            </div>
          </div>
        </a-col>
      </a-row>

      <div class="action-buttons">
        <a-button type="primary" @click="saveHealthConfig" :loading="savingConfig" size="large" class="save-btn">
          <a-icon type="save" />
          保存配置
        </a-button>
        <a-button @click="triggerHealthCheck" :loading="triggeringHealthCheck" size="large" class="trigger-btn">
          <a-icon type="thunderbolt" />
          立即执行健康检查
        </a-button>
      </div>
    </a-card>

    <a-card class="health-check-card" :bordered="false">
      <div slot="title" class="card-title">
        <a-icon type="database" class="title-icon" />
        缓存配置
      </div>
      <div slot="extra">
        <a-tag color="green" v-if="!savingCacheConfig">
          <a-icon type="check-circle" />
          已保存
        </a-tag>
        <a-tag color="orange" v-else>
          <a-icon type="loading" />
          保存中
        </a-tag>
      </div>

      <a-row :gutter="16" class="config-row">
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="cloud-server" />
              Prompt Cache 开关
            </div>
            <a-switch
              v-model="anthropicPromptCacheEnabled"
              checked-children="开"
              un-checked-children="关"
            />
            <div class="config-hint">
              <a-icon type="bulb" />
              仅对 Anthropic `/v1/messages` 注入官方缓存元数据
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="eye" />
              用户端显示
            </div>
            <a-switch
              v-model="anthropicPromptCacheUserVisible"
              checked-children="显示"
              un-checked-children="隐藏"
            />
            <div class="config-hint">
              <a-icon type="bulb" />
              开启后，用户可看到真实上游缓存读取/创建
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="history" />
              历史缓存
            </div>
            <a-switch
              v-model="anthropicPromptCacheHistoryEnabled"
              checked-children="开"
              un-checked-children="关"
            />
            <div class="config-hint">
              <a-icon type="bulb" />
              给最近一轮用户消息打 5m/1h 缓存断点
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="clock-circle" />
              静态 TTL
            </div>
            <a-select v-model="anthropicPromptCacheStaticTtl" class="config-input">
              <a-select-option value="5m">5m</a-select-option>
              <a-select-option value="1h">1h</a-select-option>
            </a-select>
            <div class="config-hint">
              <a-icon type="bulb" />
              优先缓存稳定的 tools/system 前缀
            </div>
          </div>
        </a-col>
      </a-row>

      <a-row :gutter="16" class="config-row">
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="clock-circle" />
              历史 TTL
            </div>
            <a-select v-model="anthropicPromptCacheHistoryTtl" class="config-input">
              <a-select-option value="5m">5m</a-select-option>
              <a-select-option value="1h">1h</a-select-option>
            </a-select>
            <div class="config-hint">
              <a-icon type="bulb" />
              当前建议先使用 5m，保证兼容性优先
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="calculator" />
              计费口径
            </div>
            <a-select v-model="anthropicPromptCacheBillingMode" class="config-input">
              <a-select-option value="logical">logical</a-select-option>
              <a-select-option value="actual_upstream">actual_upstream</a-select-option>
            </a-select>
            <div class="config-hint">
              <a-icon type="bulb" />
              默认按逻辑 Token 计费，不让缓存影响用户账单
            </div>
          </div>
        </a-col>
      </a-row>

      <a-row :gutter="16" class="config-row">
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="branches" />
              会话压缩开关
            </div>
            <a-switch
              v-model="conversationStateCompactionEnabled"
              checked-children="开"
              un-checked-children="关"
            />
            <div class="config-hint">
              <a-icon type="bulb" />
              启用后对 Anthropic 长对话进行会话识别与历史压缩
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="deployment-unit" />
              执行阶段
            </div>
            <a-select v-model="conversationStateCompactionStage" class="config-input">
              <a-select-option value="off">off</a-select-option>
              <a-select-option value="shadow">shadow</a-select-option>
              <a-select-option value="non_stream_active">non_stream_active</a-select-option>
              <a-select-option value="stream_shadow">stream_shadow</a-select-option>
              <a-select-option value="stream_active">stream_active</a-select-option>
            </a-select>
            <div class="config-hint">
              <a-icon type="bulb" />
              建议先 `shadow`，确认稳定后再开 `non_stream_active`
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="profile" />
              压缩模式
            </div>
            <a-select v-model="conversationStateCompactionMode" class="config-input">
              <a-select-option value="safe_history">safe_history</a-select-option>
              <a-select-option value="stateful_preferred">stateful_preferred</a-select-option>
            </a-select>
            <div class="config-hint">
              <a-icon type="bulb" />
              当前默认只压缩已完成历史，不压 system/tools
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="eye" />
              用户端显示
            </div>
            <a-switch
              v-model="conversationStateUserVisible"
              checked-children="显示"
              un-checked-children="隐藏"
            />
            <div class="config-hint">
              <a-icon type="bulb" />
              开启后用户可看到会话压缩 shadow/active 收益
            </div>
          </div>
        </a-col>
      </a-row>

      <a-row :gutter="16" class="config-row">
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="history" />
              最近精确轮数
            </div>
            <a-input-number
              v-model="conversationStateRecentTurns"
              :min="2"
              :max="20"
              class="config-input"
            >
              <template slot="addonAfter">轮</template>
            </a-input-number>
            <div class="config-hint">
              <a-icon type="bulb" />
              历史压缩时始终保留最近若干轮完整对话
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="fund" />
              触发阈值
            </div>
            <a-input-number
              v-model="conversationStateTriggerTokens"
              :min="1000"
              :max="200000"
              :step="500"
              class="config-input"
            >
              <template slot="addonAfter">tok</template>
            </a-input-number>
            <div class="config-hint">
              <a-icon type="bulb" />
              原始估算输入 token 超过阈值才考虑压缩
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="sync" />
              异步检查点
            </div>
            <a-switch
              v-model="conversationStateAsyncCheckpointEnabled"
              checked-children="开"
              un-checked-children="关"
            />
            <div class="config-hint">
              <a-icon type="bulb" />
              默认开启，避免摘要生成阻塞主请求
            </div>
          </div>
        </a-col>
      </a-row>

      <a-row :gutter="16" class="config-row">
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="database" />
              内部分析开关
            </div>
            <a-switch
              v-model="requestBodyCacheEnabled"
              checked-children="开"
              un-checked-children="关"
            />
            <div class="config-hint">
              <a-icon type="bulb" />
              仅执行系统内部请求体缓存分析，不修改上游请求
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="eye" />
              用户端可见
            </div>
            <a-switch
              v-model="requestBodyCacheUserVisible"
              checked-children="显示"
              un-checked-children="隐藏"
            />
            <div class="config-hint">
              <a-icon type="bulb" />
              开启后，用户可在账单与使用页看到缓存读取/创建
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="clock-circle" />
              缓存 TTL
            </div>
            <a-input-number
              v-model="requestBodyCacheTtl"
              :min="60"
              :max="86400"
              class="config-input"
            >
              <template slot="addonAfter">秒</template>
            </a-input-number>
            <div class="config-hint">
              <a-icon type="bulb" />
              默认 1800 秒（30 分钟）
            </div>
          </div>
        </a-col>
        <a-col :xs="24" :sm="12" :lg="6" class="config-col">
          <div class="config-item">
            <div class="config-label">
              <a-icon type="filter" />
              最小片段长度
            </div>
            <a-input-number
              v-model="requestBodyCacheMinChars"
              :min="32"
              :max="8192"
              class="config-input"
            >
              <template slot="addonAfter">字符</template>
            </a-input-number>
            <div class="config-hint">
              <a-icon type="bulb" />
              过小片段仅统计为跳过，避免缓存碎片化
            </div>
          </div>
        </a-col>
      </a-row>

      <div class="action-buttons">
        <a-button type="primary" @click="saveCacheConfig" :loading="savingCacheConfig" size="large" class="save-btn">
          <a-icon type="save" />
          保存缓存配置
        </a-button>
      </div>
    </a-card>

    <!-- System Config Table -->
    <a-card class="config-table-card" :bordered="false">
      <div slot="title" class="card-title">
        <a-icon type="database" class="title-icon" />
        系统配置列表
      </div>

      <a-table
        :columns="columns"
        :data-source="configList"
        :loading="loading"
        :pagination="false"
        :scroll="{ x: 1080 }"
        row-key="id"
        size="middle"
        :row-class-name="(record, index) => index % 2 === 0 ? 'table-row-light' : 'table-row-dark'"
      >
        <template slot="configName" slot-scope="text, record">
          <div class="config-name-cell">
            <a-icon type="setting" class="config-icon" />
            <span class="config-name-text">{{ configKeyMap[record.config_key] || record.config_key }}</span>
          </div>
        </template>

        <template slot="configKey" slot-scope="text">
          <code class="config-key-code">{{ text }}</code>
        </template>

        <template slot="configValue" slot-scope="text">
          <div class="config-value-cell">
            <span :title="text" class="config-value-text">
              {{ text && text.length > 80 ? text.substring(0, 80) + '...' : (text || '-') }}
            </span>
          </div>
        </template>

        <template slot="configType" slot-scope="text">
          <a-tag :color="getTypeColor(text)">{{ text || 'string' }}</a-tag>
        </template>

        <template slot="action" slot-scope="text, record">
          <a @click="handleEdit(record)" class="edit-link">
            <a-icon type="edit" />
            编辑
          </a>
        </template>
      </a-table>
    </a-card>

    <!-- Edit Config Modal -->
    <a-modal
      :visible="modalVisible"
      :confirm-loading="modalLoading"
      @ok="handleModalOk"
      @cancel="modalVisible = false"
      :width="600"
      :class="'config-modal'"
    >
      <div slot="title" class="modal-title">
        <a-icon type="edit" />
        编辑配置
      </div>

      <a-form layout="vertical" class="config-form">
        <a-form-item label="配置项">
          <a-input :value="editForm.config_key" disabled class="disabled-input" />
        </a-form-item>
        <a-form-item label="描述">
          <div class="description-text">
            <a-icon type="info-circle" />
            {{ editForm.description || '无描述' }}
          </div>
        </a-form-item>
        <a-form-item label="类型">
          <a-tag :color="getTypeColor(editForm.config_type)">{{ editForm.config_type || 'string' }}</a-tag>
        </a-form-item>
        <a-form-item label="值">
          <a-textarea
            v-if="editForm.config_type === 'json' || (editForm.config_value && editForm.config_value.length > 50)"
            v-model="editForm.config_value"
            :rows="6"
            placeholder="请输入配置值"
            class="config-textarea"
          />
          <a-input-number
            v-else-if="editForm.config_type === 'number' || editForm.config_type === 'integer'"
            v-model="editForm.config_value_number"
            style="width: 100%;"
            class="config-input"
          />
          <a-switch
            v-else-if="editForm.config_type === 'boolean'"
            :checked="editForm.config_value === 'true'"
            @change="val => editForm.config_value = val ? 'true' : 'false'"
            checked-children="开"
            un-checked-children="关"
          />
          <a-input
            v-else
            v-model="editForm.config_value"
            placeholder="请输入配置值"
            class="config-input"
          />
        </a-form-item>
      </a-form>
    </a-modal>

    <!-- Success Animation -->
    <transition name="success-fade">
      <div v-if="showSuccessAnimation" class="success-overlay">
        <div class="success-checkmark">
          <a-icon type="check-circle" />
        </div>
      </div>
    </transition>
  </div>
</template>

<script>
import { listConfigs, updateConfig, triggerHealthCheck } from '@/api/system'

export default {
  name: 'SystemConfig',
  data() {
    return {
      loading: false,
      configList: [],
      healthCheckInterval: 300,
      healthCheckMessage: '你好',
      priceMultiplier: 1.0,
      tokenMultiplier: 1.0,
      promotionRewardPercent: 20,
      circuitBreakerThreshold: 5,
      circuitBreakerRecovery: 600,
      maxRetryCount: 3,
      anthropicPromptCacheEnabled: false,
      anthropicPromptCacheUserVisible: false,
      anthropicPromptCacheHistoryEnabled: true,
      anthropicPromptCacheStaticTtl: '5m',
      anthropicPromptCacheHistoryTtl: '5m',
      anthropicPromptCacheBillingMode: 'logical',
      conversationStateCompactionEnabled: false,
      conversationStateUserVisible: false,
      conversationStateAsyncCheckpointEnabled: true,
      conversationStateCompactionStage: 'shadow',
      conversationStateCompactionMode: 'safe_history',
      conversationStateRecentTurns: 6,
      conversationStateTriggerTokens: 12000,
      requestBodyCacheEnabled: false,
      requestBodyCacheUserVisible: false,
      requestBodyCacheTtl: 1800,
      requestBodyCacheMinChars: 256,
      triggeringHealthCheck: false,
      savingConfig: false,
      savingCacheConfig: false,
      showSuccessAnimation: false,
      configKeyMap: {
        'health_check_interval': '健康检查间隔',
        'circuit_breaker_threshold': '熔断阈值',
        'circuit_breaker_recovery': '熔断恢复时间',
        'health_check_test_message': '测试消息',
        'price_multiplier': '价格倍率',
        'token_multiplier': '统一Token倍率',
        'promotion_reward_rate': '推广返利比例',
        'max_retry_count': '上游失败重试次数',
        'max_message_length': '最大消息长度',
        'max_context_tokens': '最大上下文Token数',
        'anthropic_prompt_cache_enabled': 'Anthropic Prompt Cache 开关',
        'anthropic_prompt_cache_user_visible': 'Anthropic Prompt Cache 用户可见',
        'anthropic_prompt_cache_history_enabled': 'Anthropic Prompt Cache 历史缓存',
        'anthropic_prompt_cache_static_ttl': 'Anthropic Prompt Cache 静态 TTL',
        'anthropic_prompt_cache_history_ttl': 'Anthropic Prompt Cache 历史 TTL',
        'anthropic_prompt_cache_beta_header': 'Anthropic Prompt Cache Beta Header',
        'anthropic_prompt_cache_billing_mode': 'Anthropic Prompt Cache 计费口径',
        'conversation_state_compaction_enabled': '会话压缩开关',
        'conversation_state_compaction_stage': '会话压缩阶段',
        'conversation_state_compaction_mode': '会话压缩模式',
        'conversation_state_compaction_recent_turns': '保留最近精确轮数',
        'conversation_state_compaction_trigger_tokens': '触发压缩阈值',
        'conversation_state_user_visible': '用户端显示会话压缩',
        'conversation_state_async_checkpoint_enabled': '异步检查点构建',
        'request_body_cache_enabled': '请求体缓存开关',
        'request_body_cache_user_visible': '用户端显示缓存',
        'request_body_cache_ttl_seconds': '请求体缓存TTL',
        'request_body_cache_min_chars': '最小缓存片段长度',
        'request_body_cache_formats': '请求体缓存格式'
      },
      columns: [
        {
          title: '配置名称',
          key: 'configName',
          width: 180,
          scopedSlots: { customRender: 'configName' }
        },
        {
          title: '配置项',
          dataIndex: 'config_key',
          key: 'configKey',
          width: 220,
          scopedSlots: { customRender: 'configKey' }
        },
        {
          title: '值',
          dataIndex: 'config_value',
          key: 'configValue',
          scopedSlots: { customRender: 'configValue' }
        },
        {
          title: '类型',
          dataIndex: 'config_type',
          key: 'configType',
          width: 100,
          scopedSlots: { customRender: 'configType' }
        },
        { title: '描述', dataIndex: 'description', key: 'description', ellipsis: true },
        {
          title: '操作',
          key: 'action',
          width: 100,
          scopedSlots: { customRender: 'action' }
        }
      ],
      // Edit Modal
      modalVisible: false,
      modalLoading: false,
      editId: null,
      editForm: {
        config_key: '',
        config_value: '',
        config_value_number: 0,
        config_type: 'string',
        description: ''
      }
    }
  },
  mounted() {
    this.fetchList()
  },
  methods: {
    async fetchList() {
      this.loading = true
      try {
        const res = await listConfigs()
        this.configList = res.data || []

        // Load health check configs
        this.configList.forEach(config => {
          if (config.config_key === 'health_check_interval') {
            this.healthCheckInterval = Number(config.config_value) || 300
          } else if (config.config_key === 'health_check_test_message') {
            this.healthCheckMessage = config.config_value || '你好'
          } else if (config.config_key === 'price_multiplier') {
            this.priceMultiplier = Number(config.config_value) || 1.0
          } else if (config.config_key === 'token_multiplier') {
            this.tokenMultiplier = Number(config.config_value) || 1.0
          } else if (config.config_key === 'promotion_reward_rate') {
            const rate = Number(config.config_value)
            this.promotionRewardPercent = Number.isNaN(rate) ? 20 : Number((rate * 100).toFixed(2))
          } else if (config.config_key === 'circuit_breaker_threshold') {
            this.circuitBreakerThreshold = Number(config.config_value) || 5
          } else if (config.config_key === 'circuit_breaker_recovery') {
            this.circuitBreakerRecovery = Number(config.config_value) || 600
          } else if (config.config_key === 'max_retry_count') {
            this.maxRetryCount = Number(config.config_value)
            if (Number.isNaN(this.maxRetryCount)) {
              this.maxRetryCount = 3
            }
          } else if (config.config_key === 'anthropic_prompt_cache_enabled') {
            this.anthropicPromptCacheEnabled = String(config.config_value).toLowerCase() === 'true'
          } else if (config.config_key === 'anthropic_prompt_cache_user_visible') {
            this.anthropicPromptCacheUserVisible = String(config.config_value).toLowerCase() === 'true'
          } else if (config.config_key === 'anthropic_prompt_cache_history_enabled') {
            this.anthropicPromptCacheHistoryEnabled = String(config.config_value).toLowerCase() === 'true'
          } else if (config.config_key === 'anthropic_prompt_cache_static_ttl') {
            this.anthropicPromptCacheStaticTtl = config.config_value || '5m'
          } else if (config.config_key === 'anthropic_prompt_cache_history_ttl') {
            this.anthropicPromptCacheHistoryTtl = config.config_value || '5m'
          } else if (config.config_key === 'anthropic_prompt_cache_billing_mode') {
            this.anthropicPromptCacheBillingMode = config.config_value || 'logical'
          } else if (config.config_key === 'conversation_state_compaction_enabled') {
            this.conversationStateCompactionEnabled = String(config.config_value).toLowerCase() === 'true'
          } else if (config.config_key === 'conversation_state_user_visible') {
            this.conversationStateUserVisible = String(config.config_value).toLowerCase() === 'true'
          } else if (config.config_key === 'conversation_state_async_checkpoint_enabled') {
            this.conversationStateAsyncCheckpointEnabled = String(config.config_value).toLowerCase() === 'true'
          } else if (config.config_key === 'conversation_state_compaction_stage') {
            this.conversationStateCompactionStage = config.config_value || 'shadow'
          } else if (config.config_key === 'conversation_state_compaction_mode') {
            this.conversationStateCompactionMode = config.config_value || 'safe_history'
          } else if (config.config_key === 'conversation_state_compaction_recent_turns') {
            this.conversationStateRecentTurns = Number(config.config_value) || 6
          } else if (config.config_key === 'conversation_state_compaction_trigger_tokens') {
            this.conversationStateTriggerTokens = Number(config.config_value) || 12000
          } else if (config.config_key === 'request_body_cache_enabled') {
            this.requestBodyCacheEnabled = String(config.config_value).toLowerCase() === 'true'
          } else if (config.config_key === 'request_body_cache_user_visible') {
            this.requestBodyCacheUserVisible = String(config.config_value).toLowerCase() === 'true'
          } else if (config.config_key === 'request_body_cache_ttl_seconds') {
            this.requestBodyCacheTtl = Number(config.config_value) || 1800
          } else if (config.config_key === 'request_body_cache_min_chars') {
            this.requestBodyCacheMinChars = Number(config.config_value) || 256
          }
        })
      } catch (err) {
        this.$message.error('获取配置失败')
        console.error('Failed to fetch configs:', err)
      } finally {
        this.loading = false
      }
    },
    async saveHealthConfig() {
      this.savingConfig = true
      try {
        const updates = [
          { key: 'health_check_interval', value: this.healthCheckInterval },
          { key: 'health_check_test_message', value: this.healthCheckMessage },
          { key: 'price_multiplier', value: this.priceMultiplier },
          { key: 'token_multiplier', value: this.tokenMultiplier },
          { key: 'promotion_reward_rate', value: (Number(this.promotionRewardPercent || 0) / 100).toFixed(6) },
          { key: 'circuit_breaker_threshold', value: this.circuitBreakerThreshold },
          { key: 'max_retry_count', value: this.maxRetryCount },
          { key: 'circuit_breaker_recovery', value: this.circuitBreakerRecovery }
        ]

        for (const update of updates) {
          const config = this.configList.find(c => c.config_key === update.key)
          if (config) {
            await updateConfig(config.id, { config_value: String(update.value) })
          }
        }

        this.$message.success('配置保存成功')
        this.showSuccessAnimation = true
        setTimeout(() => {
          this.showSuccessAnimation = false
        }, 1500)
        this.fetchList()
      } catch (err) {
        this.$message.error('配置保存失败')
        console.error('Failed to save config:', err)
      } finally {
        this.savingConfig = false
      }
    },
    async saveCacheConfig() {
      this.savingCacheConfig = true
      try {
        const updates = [
          { key: 'anthropic_prompt_cache_enabled', value: this.anthropicPromptCacheEnabled ? 'true' : 'false' },
          { key: 'anthropic_prompt_cache_user_visible', value: this.anthropicPromptCacheUserVisible ? 'true' : 'false' },
          { key: 'anthropic_prompt_cache_history_enabled', value: this.anthropicPromptCacheHistoryEnabled ? 'true' : 'false' },
          { key: 'anthropic_prompt_cache_static_ttl', value: this.anthropicPromptCacheStaticTtl },
          { key: 'anthropic_prompt_cache_history_ttl', value: this.anthropicPromptCacheHistoryTtl },
          { key: 'anthropic_prompt_cache_billing_mode', value: this.anthropicPromptCacheBillingMode },
          { key: 'conversation_state_compaction_enabled', value: this.conversationStateCompactionEnabled ? 'true' : 'false' },
          { key: 'conversation_state_user_visible', value: this.conversationStateUserVisible ? 'true' : 'false' },
          { key: 'conversation_state_async_checkpoint_enabled', value: this.conversationStateAsyncCheckpointEnabled ? 'true' : 'false' },
          { key: 'conversation_state_compaction_stage', value: this.conversationStateCompactionStage },
          { key: 'conversation_state_compaction_mode', value: this.conversationStateCompactionMode },
          { key: 'conversation_state_compaction_recent_turns', value: String(this.conversationStateRecentTurns) },
          { key: 'conversation_state_compaction_trigger_tokens', value: String(this.conversationStateTriggerTokens) },
          { key: 'request_body_cache_enabled', value: this.requestBodyCacheEnabled ? 'true' : 'false' },
          { key: 'request_body_cache_user_visible', value: this.requestBodyCacheUserVisible ? 'true' : 'false' },
          { key: 'request_body_cache_ttl_seconds', value: String(this.requestBodyCacheTtl) },
          { key: 'request_body_cache_min_chars', value: String(this.requestBodyCacheMinChars) }
        ]

        for (const update of updates) {
          const config = this.configList.find(c => c.config_key === update.key)
          if (config) {
            await updateConfig(config.id, { config_value: update.value })
          }
        }

        this.$message.success('缓存配置保存成功')
        this.fetchList()
      } catch (err) {
        this.$message.error('缓存配置保存失败')
        console.error('Failed to save cache config:', err)
      } finally {
        this.savingCacheConfig = false
      }
    },
    async triggerHealthCheck() {
      this.triggeringHealthCheck = true
      try {
        await triggerHealthCheck()
        this.$message.success('健康检查已触发，请稍后查看健康监控页面')
      } catch (err) {
        this.$message.error('触发健康检查失败')
        console.error('Failed to trigger health check:', err)
      } finally {
        this.triggeringHealthCheck = false
      }
    },
    handleEdit(record) {
      this.editId = record.id
      this.editForm = {
        config_key: record.config_key,
        config_value: record.config_value || '',
        config_value_number: Number(record.config_value) || 0,
        config_type: record.config_type || 'string',
        description: record.description || ''
      }
      this.modalVisible = true
    },
    async handleModalOk() {
      this.modalLoading = true
      try {
        let value = this.editForm.config_value
        if (this.editForm.config_type === 'number' || this.editForm.config_type === 'integer') {
          value = String(this.editForm.config_value_number)
        }
        await updateConfig(this.editId, {
          config_value: value
        })
        this.$message.success('配置更新成功')
        this.modalVisible = false
        this.fetchList()
      } catch (err) {
        this.$message.error('配置更新失败')
        console.error('Failed to update config:', err)
      } finally {
        this.modalLoading = false
      }
    },
    getTypeColor(type) {
      const colorMap = {
        'string': 'blue',
        'number': 'green',
        'integer': 'green',
        'boolean': 'purple',
        'json': 'orange'
      }
      return colorMap[type] || 'default'
    }
  }
}
</script>

<style lang="less" scoped>
.system-config-page {
  padding: 0;

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    margin-bottom: 16px;

    .header-content {
      display: flex;
      align-items: center;
      gap: 12px;
      min-width: 0;

      .header-icon {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 40px;
        height: 40px;
        border-radius: 12px;
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        color: var(--ios-blue, #007aff);
        font-size: 20px;
        flex-shrink: 0;
      }

      .page-title {
        margin: 0;
        font-size: 22px;
        font-weight: 700;
        letter-spacing: -0.025em;
        color: var(--ios-label-primary, #1c1c1e);
        line-height: 1.25;
      }

      .page-subtitle {
        margin: 3px 0 0 0;
        font-size: 13px;
        color: var(--ios-label-tertiary, #6e6e73);
      }
    }

    .refresh-btn {
      height: 36px;
      padding: 0 16px;
      border-radius: 10px;
      font-weight: 500;
      flex-shrink: 0;
    }
  }

  .health-check-card,
  .config-table-card {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    margin-bottom: 16px;

    /deep/ .ant-card-head {
      background: transparent;
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      padding: 0 20px;
      min-height: 52px;

      .card-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 15px;
        font-weight: 600;
        color: var(--ios-label-primary, #1c1c1e);

        .title-icon {
          font-size: 16px;
          color: var(--ios-blue, #007aff);
        }
      }
    }

    /deep/ .ant-card-body {
      padding: 18px 20px;
    }
  }

  .config-row {
    display: flex;
    flex-wrap: wrap;
    margin-bottom: 0;
  }

  .config-col {
    margin-bottom: 14px;
    display: flex;
  }

  .config-item {
    width: 100%;
    display: flex;
    flex-direction: column;
    padding: 14px;
    border-radius: 12px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border: 0.5px solid rgba(60, 60, 67, 0.06);

    .config-label {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 13px;
      font-weight: 600;
      color: var(--ios-label-primary, #1c1c1e);
      margin-bottom: 10px;
      line-height: 1.4;

      .anticon {
        color: var(--ios-blue, #007aff);
        font-size: 14px;
        flex-shrink: 0;
      }
    }

    .config-input {
      width: 100%;
      font-variant-numeric: tabular-nums;
    }

    /deep/ .ant-input,
    /deep/ .ant-input-number,
    /deep/ .ant-select-selection--single {
      min-height: 40px;
      border-radius: 10px;
    }

    /deep/ .ant-input-number-input {
      height: 38px;
      font-variant-numeric: tabular-nums;
    }

    /deep/ .ant-select-selection__rendered {
      line-height: 38px;
    }

    /deep/ .ant-switch {
      align-self: flex-start;
      margin: 8px 0;
    }

    .config-hint {
      display: flex;
      align-items: flex-start;
      gap: 5px;
      font-size: 12px;
      line-height: 1.45;
      color: var(--ios-label-tertiary, #6e6e73);
      margin-top: 8px;

      .anticon {
        color: var(--ios-orange-dot, #ff9500);
        margin-top: 2px;
        flex-shrink: 0;
      }
    }
  }

  .action-buttons {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    padding-top: 6px;

    .save-btn,
    .trigger-btn {
      height: 40px;
      padding: 0 22px;
      border-radius: 10px;
      font-size: 14px;
      font-weight: 600;
    }

    .save-btn {
      background: var(--ios-blue, #007aff);
      border-color: var(--ios-blue, #007aff);
      color: #ffffff;

      &:hover,
      &:focus {
        background: var(--ios-blue-hover, #0066d6);
        border-color: var(--ios-blue-hover, #0066d6);
      }
    }

    .trigger-btn {
      background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
      border-color: var(--ios-hairline-strong, rgba(60, 60, 67, 0.16));
      color: var(--ios-label-primary, #1c1c1e);

      &:hover,
      &:focus {
        color: var(--ios-blue, #007aff);
        border-color: rgba(0, 122, 255, 0.35);
        background: #ffffff;
      }
    }
  }

  .config-name-cell {
    display: flex;
    align-items: center;
    gap: 8px;

    .config-icon {
      color: var(--ios-blue, #007aff);
      font-size: 14px;
      flex-shrink: 0;
    }

    .config-name-text {
      font-weight: 600;
      color: var(--ios-label-primary, #1c1c1e);
    }
  }

  .config-key-code {
    display: inline-block;
    padding: 3px 8px;
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    border: 0.5px solid rgba(0, 122, 255, 0.18);
    border-radius: 6px;
    font-size: 12px;
    color: var(--ios-blue, #007aff);
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
    font-weight: 500;
    word-break: break-all;
  }

  .config-value-cell {
    .config-value-text {
      color: var(--ios-label-secondary, #48484a);
      font-size: 13px;
      font-variant-numeric: tabular-nums;
      word-break: break-all;
    }
  }

  .edit-link {
    color: var(--ios-blue, #007aff);
    font-weight: 500;
    white-space: nowrap;

    &:hover {
      color: var(--ios-blue-hover, #0066d6);
    }

    .anticon {
      margin-right: 4px;
    }
  }

  /deep/ .ant-table {
    .table-row-light {
      background: transparent;
    }

    .table-row-dark {
      background: rgba(242, 245, 250, 0.36);
    }

    .ant-table-tbody > tr > td {
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    }

    .ant-table-tbody > tr:hover > td {
      background: var(--ios-hover-bg, rgba(118, 118, 128, 0.065)) !important;
    }
  }

  .config-modal {
    /deep/ .ant-modal-header {
      background: transparent;
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));

      .modal-title {
        display: flex;
        align-items: center;
        gap: 8px;
        color: var(--ios-label-primary, #1c1c1e);
        font-size: 16px;
        font-weight: 600;

        .anticon {
          font-size: 16px;
          color: var(--ios-blue, #007aff);
        }
      }
    }

    /deep/ .ant-modal-body {
      padding: 20px 22px;
    }

    .config-form {
      .disabled-input {
        background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
        color: var(--ios-label-secondary, #48484a);
        font-family: var(--ios-font-mono);
        cursor: not-allowed;
      }

      .description-text {
        display: flex;
        align-items: flex-start;
        gap: 8px;
        padding: 10px 12px;
        background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
        border-radius: 10px;
        color: var(--ios-label-secondary, #48484a);
        font-size: 13px;
        line-height: 1.5;

        .anticon {
          color: var(--ios-blue, #007aff);
          margin-top: 3px;
          flex-shrink: 0;
        }
      }

      .config-textarea {
        border-radius: 10px;
        font-family: var(--ios-font-mono);
        font-size: 13px;
      }
    }
  }

  .success-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(15, 23, 42, 0.25);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 9999;

    .success-checkmark {
      width: 96px;
      height: 96px;
      border-radius: 24px;
      background: rgba(255, 255, 255, 0.96);
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      box-shadow: var(--ios-shadow-dock);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 48px;
      color: var(--ios-green-dot, #34c759);
    }
  }
}

.success-fade-enter-active,
.success-fade-leave-active {
  transition: opacity 0.24s ease;
}

.success-fade-enter,
.success-fade-leave-to {
  opacity: 0;
}

@media (max-width: 768px) {
  .system-config-page {
    .page-header {
      align-items: flex-start;

      .header-content {
        width: 100%;

        .page-title {
          font-size: 20px;
        }
      }

      .refresh-btn {
        width: 100%;
        height: 40px;
      }
    }

    .health-check-card,
    .config-table-card {
      border-radius: 16px;

      /deep/ .ant-card-head {
        padding: 0 14px;
        min-height: 46px;
      }

      /deep/ .ant-card-body {
        padding: 14px;
      }
    }

    .config-col {
      margin-bottom: 10px;
    }

    .config-item {
      padding: 12px;
    }

    .action-buttons {
      flex-direction: column;
      gap: 10px;

      .save-btn,
      .trigger-btn {
        width: 100%;
      }
    }

    .config-modal {
      /deep/ .ant-modal-body {
        padding: 16px;
      }
    }
  }
}
</style>

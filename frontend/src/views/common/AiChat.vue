<template>
  <div class="ai-chat">
    <!-- Left: Session List -->
    <div class="chat-sidebar" :class="{ 'chat-sidebar--collapsed': sidebarCollapsed }">
      <SessionList
        :sessions="sessions"
        :currentId="currentSessionId"
        @new-session="handleNewSession"
        @select="handleSelectSession"
        @delete="handleDeleteSession"
        @clear-all="handleClearAll"
      />
    </div>

    <!-- Mobile overlay -->
    <div
      v-if="!sidebarCollapsed && isMobile"
      class="sidebar-overlay"
      @click="sidebarCollapsed = true"
    ></div>

    <!-- Center: Chat Area -->
    <div class="chat-main">
      <!-- Top bar -->
      <div class="chat-topbar">
        <div class="topbar-left">
          <a-icon
            class="sidebar-toggle"
            :type="sidebarCollapsed ? 'menu-unfold' : 'menu-fold'"
            @click="sidebarCollapsed = !sidebarCollapsed"
          />
          <ModelSelector
            :isAdmin="isAdmin"
            :disabled="chatBusy"
            :models="modelList"
            :channels="channelList"
            :value="currentModel"
            :channelId.sync="currentChannelId"
            @change="handleModelChangeEvent"
            @channel-change="handleChannelChangeEvent"
          />
          <ChatGroupSelector v-if="!isAdmin" v-bind="groupSelectorProps" @change="selectGroup" @refresh="loadChatCatalog" />
        </div>
        <div class="topbar-right">
          <a-tooltip v-if="isImageModel || isVideoModel" :title="isVideoModel ? videoBalanceHint : imageBalanceHint">
            <a-tag color="gold" class="apikey-tag">
              <a-icon :type="isVideoModel ? 'video-camera' : 'picture'" /> 媒体积分 {{ formatCredit(imageCreditBalance) }}
            </a-tag>
          </a-tooltip>
          <a-tooltip :title="guideVisible ? '关闭调用指南' : '查看调用方式'">
            <a-button
              size="small"
              :type="guideVisible ? 'primary' : 'default'"
              class="guide-toggle-btn"
              @click="guideVisible = !guideVisible"
            >
              <a-icon type="code" />
              <span v-if="!isMobile">调用方式</span>
            </a-button>
          </a-tooltip>
        </div>
      </div>

      <!-- Messages area -->
      <div class="chat-messages" ref="messagesContainer">
        <!-- Welcome screen when no messages -->
        <div v-if="!currentMessages.length" class="welcome-screen">
          <div class="welcome-icon">
            <a-icon :type="isVideoModel ? 'video-camera' : (isImageModel ? 'picture' : 'robot')" />
          </div>
          <h2 class="welcome-title">{{ isVideoModel ? 'AI 视频' : (isImageModel ? 'AI 生图' : 'AI 对话') }}</h2>
          <p class="welcome-desc">
            {{ routeHint || imageWelcomeText }}
          </p>
        </div>

        <!-- Message list -->
        <ChatMessage
          v-for="(msg, index) in currentMessages"
          :key="index"
          :message="msg"
          :imageMap="runtimeImageMap"
          :videoMap="runtimeVideoMap"
          :streaming="streaming && index === currentMessages.length - 1 && msg.role === 'assistant'"
          @open-image="handleOpenCachedImage"
          @preview-image="handlePreviewCachedImage"
          @download-image="handleDownloadCachedImage"
          @edit-generated-image="handleEditGeneratedImage"
          @regenerate-image="handleRegenerateImage"
        />

        <!-- Error message -->
        <div v-if="errorMsg" class="error-bubble">
          <a-icon type="exclamation-circle" />
          <span>{{ errorMsg }}</span>
        </div>
      </div>

      <!-- Input area -->
      <div class="chat-input-area">
        <div v-if="isImageModel" class="image-toolbar">
          <div class="image-toolbar-item image-toolbar-item--mode">
            <div class="image-toolbar-label">模式</div>
            <a-radio-group v-model="imageActionMode" size="small" button-style="solid">
              <a-radio-button value="generate">生成</a-radio-button>
              <a-radio-button v-if="supportsImageEdit" value="edit">编辑</a-radio-button>
            </a-radio-group>
          </div>
          <div class="image-toolbar-item">
            <div class="image-toolbar-label">尺寸</div>
            <a-select v-model="selectedImageSize" size="small" style="width: 110px">
              <a-select-option v-for="size in currentImageSizeOptions" :key="size" :value="size">
                {{ size }}
              </a-select-option>
            </a-select>
          </div>
          <div class="image-toolbar-item">
            <div class="image-toolbar-label">比例</div>
            <a-select v-model="selectedAspectRatio" size="small" style="width: 128px">
              <a-select-option v-for="ratio in aspectRatioOptions" :key="ratio" :value="ratio">
                {{ getAspectRatioLabel(ratio) }}
              </a-select-option>
            </a-select>
          </div>
          <div class="image-toolbar-note">{{ imageBalanceHint }}</div>
        </div>
        <div v-if="isVideoModel" class="image-toolbar video-toolbar">
          <div class="image-toolbar-item image-toolbar-item--mode">
            <div class="image-toolbar-label">模式</div>
            <a-radio-group v-model="videoActionMode" size="small" button-style="solid">
              <a-radio-button value="text" :disabled="videoCapabilities.supports_text_to_video === false">文生视频</a-radio-button>
              <a-radio-button value="image" :disabled="videoCapabilities.supports_image_to_video === false">图生视频</a-radio-button>
            </a-radio-group>
          </div>
          <div class="image-toolbar-item">
            <div class="image-toolbar-label">时长</div>
            <a-select v-model="selectedVideoSeconds" size="small" style="width: 88px">
              <a-select-option v-for="seconds in videoSecondsOptions" :key="seconds" :value="seconds">
                {{ seconds }} 秒
              </a-select-option>
            </a-select>
          </div>
          <div class="image-toolbar-item">
            <div class="image-toolbar-label">画面</div>
            <a-select v-model="selectedVideoSize" size="small" style="width: 178px">
              <a-select-option v-for="size in videoSizeOptions" :key="size" :value="size">
                {{ getVideoSizeLabel(size) }}
              </a-select-option>
            </a-select>
          </div>
          <div class="image-toolbar-item">
            <div class="image-toolbar-label">清晰度</div>
            <a-select v-model="selectedVideoResolution" size="small" style="width: 88px">
              <a-select-option v-for="resolution in videoResolutionOptions" :key="resolution" :value="resolution">
                {{ resolution }}
              </a-select-option>
            </a-select>
          </div>
          <div class="image-toolbar-item">
            <div class="image-toolbar-label">预设</div>
            <a-select v-model="selectedVideoPreset" size="small" style="width: 96px">
              <a-select-option v-for="preset in videoPresetOptions" :key="preset" :value="preset">
                {{ preset }}
              </a-select-option>
            </a-select>
          </div>
          <div class="image-toolbar-note">{{ videoBalanceHint }}</div>
        </div>
        <div v-if="isVideoImageMode" class="image-edit-panel">
          <input
            ref="videoReferenceInput"
            type="file"
            accept="image/*"
            class="image-edit-input"
            @change="handleVideoReferenceSelected"
          >
          <div class="image-edit-actions">
            <a-button size="small" icon="upload" @click="triggerVideoReferencePick">上传参考图</a-button>
            <a-button v-if="videoReferencePreviewUrl" size="small" @click="clearVideoReference">清除图片</a-button>
            <span class="image-edit-help">图生视频会通过异步任务生成，完成后在聊天中展示视频。</span>
          </div>
          <div v-if="videoReferencePreviewUrl" class="image-edit-preview-card">
            <img
              :src="videoReferencePreviewUrl"
              :alt="videoReferenceName || 'video reference'"
              class="image-edit-preview-image"
              @click="showImagePreview(videoReferencePreviewUrl, '', videoReferenceName || 'video-reference')"
            >
            <div class="image-edit-preview-meta">
              <div class="image-edit-preview-title">{{ videoReferenceName || '已选择参考图' }}</div>
              <div class="image-edit-preview-desc">当前将基于这张图片生成视频。</div>
            </div>
          </div>
        </div>
        <div v-if="isImageEditMode" class="image-edit-panel">
          <input
            ref="editImageInput"
            type="file"
            accept="image/*"
            class="image-edit-input"
            @change="handleEditImageSelected"
          >
          <div class="image-edit-actions">
            <a-button size="small" icon="upload" @click="triggerEditImagePick">上传原图</a-button>
            <a-button v-if="editImagePreviewUrl" size="small" @click="clearEditImage">清除图片</a-button>
            <span class="image-edit-help">支持单张图片上传，当前编辑请求固定返回 1 张图片。</span>
          </div>
          <div v-if="editImagePreviewUrl" class="image-edit-preview-card">
            <img
              :src="editImagePreviewUrl"
              :alt="editImageName || 'edit source'"
              class="image-edit-preview-image"
              @click="showImagePreview(editImagePreviewUrl, '', editImageName || 'edit-source')"
            >
            <div class="image-edit-preview-meta">
              <div class="image-edit-preview-title">{{ editImageName || '已选择图片' }}</div>
              <div class="image-edit-preview-desc">当前将基于这张图片执行编辑。</div>
            </div>
          </div>
        </div>
        <div class="input-wrapper">
          <a-textarea
            ref="chatInput"
            v-model="inputText"
            :placeholder="inputPlaceholder"
            :autoSize="{ minRows: 1, maxRows: 6 }"
            @keydown="handleKeydown"
            :disabled="!!routeHint || imageGenerating || videoGenerating"
            class="chat-textarea"
          />
          <div class="input-actions">
            <a-button
              v-if="!streaming"
              type="primary"
              shape="circle"
              :disabled="!canSend"
              :loading="imageGenerating || videoGenerating"
              @click="handleSend"
              class="send-btn"
            >
              <a-icon type="arrow-up" />
            </a-button>
            <a-button
              v-else
              type="danger"
              shape="circle"
              @click="handleStop"
              class="stop-btn"
            >
              <a-icon type="pause" />
            </a-button>
          </div>
        </div>
        <div class="input-hint">
          {{ inputHintText }}
        </div>
      </div>
    </div>

    <a-modal
      :visible="imagePreviewVisible"
      :footer="null"
      centered
      width="72vw"
      wrapClassName="image-preview-modal"
      @cancel="closeImagePreview"
    >
      <div class="image-preview-modal-body">
        <img
          v-if="imagePreviewSrc"
          :src="imagePreviewSrc"
          :alt="imagePreviewName || 'preview image'"
          class="image-preview-modal-image"
        >
        <div class="image-preview-modal-actions">
          <a-button @click="closeImagePreview">关闭</a-button>
          <a-button type="primary" @click="downloadPreviewImage">
            下载原图
          </a-button>
        </div>
      </div>
    </a-modal>

    <!-- Right: API Guide Panel -->
    <div class="guide-panel" :class="{ 'guide-panel--open': guideVisible }">
      <div class="guide-panel-header">
        <span class="guide-panel-title"><a-icon type="code" /> 调用方式</span>
        <a-icon type="close" class="guide-close-btn" @click="guideVisible = false" />
      </div>
      <div class="guide-panel-body">
        <!-- 无模型提示 -->
        <div v-if="!currentModel" class="guide-empty">
          <a-icon type="select" style="font-size: 32px; color: #ccc;" />
          <p>请先选择一个模型</p>
        </div>

        <template v-else>
          <!-- 协议信息 -->
          <div class="guide-section">
            <div class="guide-section-title">协议 / 端点</div>
            <div class="guide-info-row">
              <span class="guide-info-label">协议</span>
              <a-tag :color="guideProtocolColor" style="margin:0">
                {{ guideProtocolLabel }}
              </a-tag>
            </div>
            <div class="guide-info-row">
              <span class="guide-info-label">请求 URL</span>
              <div class="guide-code-row">
                <code class="guide-code">{{ guideEndpoint }}</code>
                <a-icon type="copy" class="guide-copy-icon" @click="copyGuide(guideEndpoint)" />
              </div>
            </div>
          </div>

          <!-- Header -->
          <div class="guide-section">
            <div class="guide-section-title">请求 Header</div>
            <template v-if="isImageEditMode || isVideoImageMode">
              <div class="guide-info-row">
                <span class="guide-info-label">Authorization</span>
                <code class="guide-code guide-code--muted">Bearer sk-你的密钥</code>
              </div>
              <div class="guide-info-row">
                <span class="guide-info-label">Content-Type</span>
                <code class="guide-code guide-code--muted">multipart/form-data</code>
              </div>
            </template>
            <template v-else-if="!isImageModel && currentModelApiType === 'anthropic'">
              <div class="guide-info-row">
                <span class="guide-info-label">x-api-key</span>
                <code class="guide-code guide-code--muted">sk-你的密钥</code>
              </div>
              <div class="guide-info-row">
                <span class="guide-info-label">anthropic-version</span>
                <code class="guide-code guide-code--muted">2023-06-01</code>
              </div>
              <div class="guide-info-row">
                <span class="guide-info-label">Content-Type</span>
                <code class="guide-code guide-code--muted">application/json</code>
              </div>
            </template>
            <template v-else>
              <div class="guide-info-row">
                <span class="guide-info-label">Authorization</span>
                <code class="guide-code guide-code--muted">Bearer sk-你的密钥</code>
              </div>
              <div class="guide-info-row">
                <span class="guide-info-label">Content-Type</span>
                <code class="guide-code guide-code--muted">application/json</code>
              </div>
            </template>
          </div>

          <!-- 请求体 -->
          <div class="guide-section">
            <div class="guide-section-title">请求体示例</div>
            <div class="guide-codeblock-wrap">
              <div class="guide-codeblock-header">
                <span>{{ guideRequestBodyLabel }}</span>
                <a-icon type="copy" class="guide-copy-icon" @click="copyGuide(guideRequestBody)" />
              </div>
              <pre class="guide-codeblock">{{ guideRequestBody }}</pre>
            </div>
          </div>

          <!-- 示例 Tabs -->
          <div class="guide-section">
            <div class="guide-section-title">代码示例</div>
            <a-tabs v-model="guideTab" size="small" class="guide-tabs">
              <a-tab-pane key="python" tab="Python">
                <div class="guide-codeblock-wrap">
                  <div class="guide-codeblock-header">
                    <span>Python</span>
                    <a-icon type="copy" class="guide-copy-icon" @click="copyGuide(guidePythonCode)" />
                  </div>
                  <pre class="guide-codeblock">{{ guidePythonCode }}</pre>
                </div>
              </a-tab-pane>
              <a-tab-pane key="curl" tab="cURL">
                <div class="guide-codeblock-wrap">
                  <div class="guide-codeblock-header">
                    <span>Shell</span>
                    <a-icon type="copy" class="guide-copy-icon" @click="copyGuide(guideCurlCode)" />
                  </div>
                  <pre class="guide-codeblock">{{ guideCurlCode }}</pre>
                </div>
              </a-tab-pane>
              <a-tab-pane key="node" tab="Node.js">
                <div class="guide-codeblock-wrap">
                  <div class="guide-codeblock-header">
                    <span>JavaScript</span>
                    <a-icon type="copy" class="guide-copy-icon" @click="copyGuide(guideNodeCode)" />
                  </div>
                  <pre class="guide-codeblock">{{ guideNodeCode }}</pre>
                </div>
              </a-tab-pane>
            </a-tabs>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script>
import 'highlight.js/styles/github-dark.css'
import ChatMessage from '@/components/chat/ChatMessage.vue'
import SessionList from '@/components/chat/SessionList.vue'
import chatGroupMixin from '@/components/chat/chatGroupMixin'
import ModelSelector from '@/components/chat/ModelSelector.vue'
import { getChatModels, getChannelsModels } from '@/api/chat'
import { getSiteConfig, getBalance } from '@/api/user'
import { getUser, getChatApiKeyStorageKey } from '@/utils/auth'
import { prepareUserApiKey } from '@/utils/userApiKey'
import { streamChat } from '@/utils/sse'
import {
  getSessions,
  createSession,
  saveSession,
  deleteSession,
  clearAll,
  autoTitle,
  saveImageCache,
  getImageCache,
  getImageCaches,
  collectSessionImageCacheKeys
} from '@/utils/chatStorage'

var DEFAULT_IMAGE_SIZES = ['512', '1K', '2K', '4K']
var DEFAULT_ASPECT_RATIO_LABELS = {
  '1:1': '1:1 方图 □',
  '16:9': '16:9 横图 ▭',
  '9:16': '9:16 竖图 ▯',
  '4:3': '4:3 横图 ▭',
  '3:4': '3:4 竖图 ▯'
}
var DEFAULT_ASPECT_RATIOS = ['1:1', '16:9', '9:16', '4:3', '3:4']
var IMAGE_REQUEST_TIMEOUT_MS = 10 * 60 * 1000
var VIDEO_REQUEST_TIMEOUT_MS = 20 * 60 * 1000
var VIDEO_SECONDS_OPTIONS = [6, 10, 12, 16, 20]
var VIDEO_SIZE_OPTIONS = ['720x1280', '1280x720', '1024x1024', '1024x1792', '1792x1024']
var VIDEO_RESOLUTION_OPTIONS = ['480p', '720p']
var VIDEO_PRESET_OPTIONS = ['normal', 'fun', 'spicy', 'custom']

export default {
  mixins: [chatGroupMixin],
  name: 'AiChat',
  components: {
    ChatMessage,
    SessionList,
    ModelSelector
  },
  data: function () {
    return {
      // Sidebar
      sidebarCollapsed: false,
      isMobile: false,
      // Sessions
      sessions: [],
      currentSessionId: '',
      // Models & Channels
      modelList: [],
      channelList: [],
      currentModel: '',
      currentChannelId: null,
      // API Key
      apiKey: '',
      // Input
      inputText: '',
      // Image generation
      imageCreditBalance: 0,
      imageGenerating: false,
      imageActionMode: 'generate',
      selectedImageSize: '1K',
      selectedAspectRatio: '1:1',
      runtimeImageMap: {},
      runtimeVideoMap: {},
      editImageFile: null,
      editImagePreviewUrl: '',
      editImageName: '',
      imagePreviewVisible: false,
      imagePreviewCacheKey: '',
      imagePreviewSrc: '',
      imagePreviewName: '',
      // Video generation
      videoGenerating: false,
      videoActionMode: 'text',
      selectedVideoSeconds: 10,
      selectedVideoSize: '1792x1024',
      selectedVideoResolution: '720p',
      selectedVideoPreset: 'normal',
      videoReferenceFile: null,
      videoReferencePreviewUrl: '',
      videoReferenceName: '',
      // Streaming state
      streaming: false,
      streamingText: '',
      abortController: null,
      // Error
      errorMsg: '',
      // Guide panel
      guideVisible: false,
      guideTab: 'python',
      apiBase: ''
    }
  },
  computed: {
    isAdmin: function () {
      return this.$route.meta && this.$route.meta.isAdmin === true
    },
    storageNamespace: function () {
      return this.isAdmin ? 'admin_ai_chat' : 'user_ai_chat'
    },
    apiKeyStorageKey: function () {
      return getChatApiKeyStorageKey(getUser(), this.isAdmin)
    },
    currentSession: function () {
      var id = this.currentSessionId
      return this.sessions.find(function (s) { return s.id === id }) || null
    },
    currentMessages: function () {
      var msgs = this.currentSession ? this.currentSession.messages : []
      // During streaming, override the last assistant message content
      // with the reactive streamingText for real-time rendering
      if (this.streaming && this.streamingText !== '' && msgs.length > 0) {
        var last = msgs[msgs.length - 1]
        if (last && last.role === 'assistant') {
          var copy = msgs.slice(0, msgs.length - 1)
          copy.push(Object.assign({}, last, { content: this.streamingText }))
          return copy
        }
      }
      return msgs
    },
    isImageModel: function () {
      return this.currentModelMeta && this.currentModelMeta.model_type === 'image'
    },
    isVideoModel: function () {
      return this.currentModelMeta && this.currentModelMeta.model_type === 'video'
    },
    supportsImageEdit: function () {
      return !!(this.currentModelMeta && this.currentModelMeta.supports_image_edit)
    },
    isImageEditMode: function () {
      return this.isImageModel && this.supportsImageEdit && this.imageActionMode === 'edit'
    },
    isVideoImageMode: function () {
      return this.isVideoModel && this.videoActionMode === 'image'
    },
    currentImageSizeOptions: function () {
      var meta = this.currentModelMeta || {}
      var rules = this.getEnabledImageResolutionRules(meta)
      if (rules.length > 0) {
        return rules.map(function (item) {
          return item.resolution_code
        })
      }
      var capabilities = Array.isArray(meta.image_size_capabilities) ? meta.image_size_capabilities : []
      return capabilities.length > 0 ? capabilities : DEFAULT_IMAGE_SIZES
    },
    aspectRatioOptions: function () {
      return DEFAULT_ASPECT_RATIOS
    },
    videoSecondsOptions: function () {
      const options = this.isVideoImageMode ? this.videoCapabilities.seconds_options_with_reference : this.videoCapabilities.seconds_options_without_reference
      if (options && options.length) return options
      var capabilities = Array.isArray(this.currentModelMeta && this.currentModelMeta.video_seconds_capabilities)
        ? this.currentModelMeta.video_seconds_capabilities
        : []
      var normalized = capabilities.map(function (item) {
        return Number(item)
      }).filter(function (item) {
        return item > 0
      })
      return normalized.length > 0 ? normalized : VIDEO_SECONDS_OPTIONS
    },
    videoSizeOptions: function () {
      var capabilities = Array.isArray(this.currentModelMeta && this.currentModelMeta.video_size_capabilities)
        ? this.currentModelMeta.video_size_capabilities
        : []
      return capabilities.length > 0 ? capabilities : VIDEO_SIZE_OPTIONS
    },
    videoResolutionOptions: function () {
      return VIDEO_RESOLUTION_OPTIONS
    },
    videoPresetOptions: function () {
      return VIDEO_PRESET_OPTIONS
    },
    currentImageCreditCost: function () {
      if (!this.isImageModel) return 0
      var meta = this.currentModelMeta || {}
      var rules = this.getEnabledImageResolutionRules(meta)
      if (rules.length > 0) {
        for (var i = 0; i < rules.length; i++) {
          if (rules[i].resolution_code === this.selectedImageSize) {
            return Number(rules[i].credit_cost || 0)
          }
        }
        var fallbackRule = rules.find(function (item) { return Number(item.is_default) === 1 }) || rules[0]
        return Number(fallbackRule.credit_cost || 0)
      }
      if ((meta.billing_type || 'token') === 'free') {
        return 0
      }
      return Number(meta.image_credit_multiplier || 1)
    },
    hasEnoughImageCredits: function () {
      if (!this.isImageModel) return true
      return Number(this.imageCreditBalance || 0) >= Number(this.currentImageCreditCost || 0)
    },
    currentVideoCreditCost: function () {
      if (!this.isVideoModel) return 0
      var meta = this.currentModelMeta || {}
      if ((meta.billing_type || 'token') === 'free') return 0
      return Number(meta.image_credit_multiplier || 0.5) * Number(this.selectedVideoSeconds || 6)
    },
    hasEnoughVideoCredits: function () {
      if (!this.isVideoModel) return true
      return Number(this.imageCreditBalance || 0) >= Number(this.currentVideoCreditCost || 0)
    },
    imageBalanceHint: function () {
      if (!this.isImageModel) return ''
      return '当前图片积分 ' + this.formatCredit(this.imageCreditBalance) +
        '，本次预计消耗 ' + this.formatCredit(this.currentImageCreditCost) + ' 积分'
    },
    videoBalanceHint: function () {
      if (!this.isVideoModel) return ''
      return '当前媒体积分 ' + this.formatCredit(this.imageCreditBalance) +
        '，本次预计消耗 ' + this.formatCredit(this.currentVideoCreditCost) + ' 积分'
    },
    imageWelcomeText: function () {
      if (this.isVideoModel) {
        return this.isVideoImageMode ? '上传参考图并输入提示词，生成动态视频' : '输入提示词后通过 Grok 生成视频'
      }
      if (!this.isImageModel) return '选择模型，开始与 AI 对话'
      if (this.isImageEditMode) return '上传原图并输入修改要求，即可返回编辑后的图片'
      return '选择生图模型，输入提示词后即可生成图片'
    },
    canSend: function () {
      return this.inputText.trim() &&
        this.currentModel &&
        !this.routeHint &&
        (!this.isVideoModel || (this.isVideoImageMode ? this.videoCapabilities.supports_image_to_video : this.videoCapabilities.supports_text_to_video) !== false) &&
        !this.streaming &&
        !this.imageGenerating &&
        !this.videoGenerating &&
        (!this.isImageEditMode || !!this.editImageFile) &&
        (!this.isVideoImageMode || !!this.videoReferenceFile) &&
        (!this.isImageModel || this.hasEnoughImageCredits) &&
        (!this.isVideoModel || this.hasEnoughVideoCredits)
    },
    currentModelApiType: function () {
      return (this.currentModelMeta && this.currentModelMeta.api_type) || 'openai'
    },
    inputPlaceholder: function () {
      if (this.routeHint) return this.routeHint
      if (!this.currentModel) return '请先选择模型...'
      if (this.isImageModel && !this.hasEnoughImageCredits) return '图片积分不足，请先充值后再生成...'
      if (this.isVideoModel && !this.hasEnoughVideoCredits) return '媒体积分不足，请先充值后再生成视频...'
      if (this.isImageEditMode && !this.editImageFile) return '请先上传一张待编辑图片，再输入你的修改要求...'
      if (this.isVideoImageMode && !this.videoReferenceFile) return '请先上传一张视频参考图，再输入视频提示词...'
      if (this.isImageEditMode) return '描述你希望如何修改这张图片，例如风格、服饰、背景、光线...'
      if (this.isVideoImageMode) return '描述参考图如何动起来，例如镜头、动作、速度和氛围...'
      if (this.isVideoModel) return '描述你想生成的视频画面、镜头运动、主体动作和风格...'
      return this.isImageModel ? '描述你想生成的画面、风格、镜头和细节...' : '输入消息...'
    },
    inputHintText: function () {
      if (this.isImageEditMode) return 'Enter 编辑图片 / Shift+Enter 换行'
      if (this.isVideoModel) return 'Enter 生成视频 / Shift+Enter 换行'
      return this.isImageModel ? 'Enter 生成图片 / Shift+Enter 换行' : 'Enter 发送 / Shift+Enter 换行'
    },

    // ---- API Guide computed ----
    relayBase: function () {
      return (this.apiBase || window.location.origin).replace(/\/+$/, '').replace(/\/v1$/i, '')
    },
    runtimeRelayBase: function () {
      var configured = (this.apiBase || '').replace(/\/+$/, '').replace(/\/v1$/i, '')
      if (!configured) return ''
      if (configured.indexOf('your-domain.com') !== -1) return ''
      if (process.env.NODE_ENV !== 'production') return ''
      try {
        var currentOrigin = window.location.origin.replace(/\/+$/, '')
        if (configured === currentOrigin) return ''
      } catch (e) {
        return ''
      }
      return configured
    },
    guideProtocolLabel: function () {
      if (this.isImageEditMode) return 'OpenAI Images Edit'
      if (this.isVideoModel) return this.isVideoImageMode ? 'Grok Video Tasks' : 'OpenAI Chat Video'
      if (this.isImageModel) return 'OpenAI Images'
      return this.currentModelApiType === 'anthropic' ? 'Anthropic Messages' : 'OpenAI Chat'
    },
    guideProtocolColor: function () {
      if (this.isImageModel || this.isVideoModel) return 'gold'
      return this.currentModelApiType === 'anthropic' ? 'purple' : 'green'
    },
    guideEndpoint: function () {
      if (this.isImageEditMode) {
        return this.relayBase + '/v1/image/edit'
      }
      if (this.isVideoImageMode) {
        return this.relayBase + '/v1/created/video'
      }
      if (this.isVideoModel) {
        return this.relayBase + '/v1/chat/completions'
      }
      if (this.isImageModel) {
        return this.relayBase + '/v1/images/generations'
      }
      if (this.currentModelApiType === 'anthropic') {
        return this.relayBase + '/v1/messages'
      }
      return this.relayBase + '/v1/chat/completions'
    },
    guideRequestBodyLabel: function () {
      return (this.isImageEditMode || this.isVideoImageMode) ? 'multipart/form-data' : 'JSON'
    },
    guideRequestBody: function () {
      var model = this.currentModel || 'your-model'
      if (this.isImageEditMode) {
        return [
          'multipart/form-data',
          'model=' + model,
          'prompt=把这张图片改成电影级赛博朋克风格',
          'image=@input.png',
          'response_format=b64_json',
          'image_size=' + this.selectedImageSize,
          'aspect_ratio=' + this.selectedAspectRatio,
          'n=1'
        ].join('\n')
      }
      if (this.isVideoImageMode) {
        return [
          'multipart/form-data',
          'model=' + model,
          'prompt=让参考图中的主体自然运动，电影感镜头推进',
          'seconds=' + this.selectedVideoSeconds,
          'size=' + this.selectedVideoSize,
          'resolution_name=' + this.selectedVideoResolution,
          'preset=' + this.selectedVideoPreset,
          'input_reference[]=@reference.png'
        ].join('\n')
      }
      if (this.isVideoModel) {
        return JSON.stringify({
          model: model,
          stream: true,
          messages: [{ role: 'user', content: '霓虹雨夜街头，电影感慢镜头追拍' }],
          video_config: this.buildVideoConfig()
        }, null, 2)
      }
      if (this.isImageModel) {
        return JSON.stringify({
          model: model,
          prompt: '生成一张电影感海报，主体突出，细节丰富',
          response_format: 'b64_json',
          image_size: this.selectedImageSize,
          aspect_ratio: this.selectedAspectRatio,
          n: 1
        }, null, 2)
      }
      if (this.currentModelApiType === 'anthropic') {
        return JSON.stringify({
          model: model,
          max_tokens: 1024,
          messages: [{ role: 'user', content: 'Hello!' }]
        }, null, 2)
      }
      return JSON.stringify({
        model: model,
        stream: false,
        messages: [
          { role: 'system', content: 'You are a helpful assistant.' },
          { role: 'user', content: 'Hello!' }
        ]
      }, null, 2)
    },
    guidePythonCode: function () {
      var model = this.currentModel || 'your-model'
      var base = this.relayBase
      if (this.isImageEditMode) {
        return `import base64
from pathlib import Path
import requests

url = "${base}/v1/image/edit"
headers = {
    "Authorization": "Bearer sk-你的密钥",
}
data = {
    "model": "${model}",
    "prompt": "把这张图片改成电影级赛博朋克风格",
    "response_format": "b64_json",
    "image_size": "${this.selectedImageSize}",
    "aspect_ratio": "${this.selectedAspectRatio}",
    "n": "1",
}

with open("input.png", "rb") as image_file:
    resp = requests.post(
        url,
        headers=headers,
        data=data,
        files={"image": ("input.png", image_file, "image/png")},
        timeout=300,
    )

resp.raise_for_status()
result = resp.json()
Path("edited.png").write_bytes(base64.b64decode(result["data"][0]["b64_json"]))
print("saved:", result.get("usage"))`
      }
      if (this.isVideoImageMode) {
        return `import requests

url = "${base}/v1/created/video"
headers = {"Authorization": "Bearer sk-你的密钥"}
data = {
    "model": "${model}",
    "prompt": "让参考图中的主体自然运动，电影感镜头推进",
    "seconds": "${this.selectedVideoSeconds}",
    "size": "${this.selectedVideoSize}",
    "resolution_name": "${this.selectedVideoResolution}",
    "preset": "${this.selectedVideoPreset}",
}

with open("reference.png", "rb") as image_file:
    resp = requests.post(
        url,
        headers=headers,
        data=data,
        files=[("input_reference[]", ("reference.png", image_file, "image/png"))],
        timeout=1200,
    )
resp.raise_for_status()
print(resp.json())`
      }
      if (this.isVideoModel) {
        return `from openai import OpenAI

client = OpenAI(
    api_key="sk-你的密钥",
    base_url="${base}/v1",
)

stream = client.chat.completions.create(
    model="${model}",
    stream=True,
    messages=[{"role": "user", "content": "霓虹雨夜街头，电影感慢镜头追拍"}],
    extra_body={
        "video_config": {
            "seconds": ${this.selectedVideoSeconds},
            "size": "${this.selectedVideoSize}",
            "resolution_name": "${this.selectedVideoResolution}",
            "preset": "${this.selectedVideoPreset}",
        }
    },
)
for event in stream:
    delta = event.choices[0].delta.content or ""
    print(delta, end="")`
      }
      if (this.isImageModel) {
        return `import base64
from pathlib import Path
import requests

url = "${base}/v1/images/generations"
headers = {
    "Authorization": "Bearer sk-你的密钥",
    "Content-Type": "application/json",
}
payload = {
    "model": "${model}",
    "prompt": "生成一张电影感海报，主体突出，细节丰富",
    "response_format": "b64_json",
    "image_size": "${this.selectedImageSize}",
    "aspect_ratio": "${this.selectedAspectRatio}",
    "n": 1,
}

resp = requests.post(url, headers=headers, json=payload, timeout=300)
resp.raise_for_status()
result = resp.json()
img = result["data"][0]
Path("generated.png").write_bytes(base64.b64decode(img["b64_json"]))
print("saved:", result.get("usage"))`
      }
      if (this.currentModelApiType === 'anthropic') {
        return `import anthropic

client = anthropic.Anthropic(
    api_key="sk-你的密钥",
    base_url="${base}",
)

message = client.messages.create(
    model="${model}",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "Hello!"}
    ]
)
print(message.content[0].text)`
      }
      return `from openai import OpenAI

client = OpenAI(
    api_key="sk-你的密钥",
    base_url="${base}/v1",
)

response = client.chat.completions.create(
    model="${model}",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello!"}
    ]
)
print(response.choices[0].message.content)`
    },
    guideCurlCode: function () {
      var model = this.currentModel || 'your-model'
      if (this.isImageEditMode) {
        return `curl -X POST "${this.guideEndpoint}" \\
  -H "Authorization: Bearer sk-你的密钥" \\
  -F "model=${model}" \\
  -F "prompt=把这张图片改成电影级赛博朋克风格" \\
  -F "image=@input.png" \\
  -F "response_format=b64_json" \\
  -F "image_size=${this.selectedImageSize}" \\
  -F "aspect_ratio=${this.selectedAspectRatio}" \\
  -F "n=1"`
      }
      if (this.isVideoImageMode) {
        return `curl -X POST "${this.guideEndpoint}" \\
  -H "Authorization: Bearer sk-你的密钥" \\
  -F "model=${model}" \\
  -F "prompt=让参考图中的主体自然运动，电影感镜头推进" \\
  -F "seconds=${this.selectedVideoSeconds}" \\
  -F "size=${this.selectedVideoSize}" \\
  -F "resolution_name=${this.selectedVideoResolution}" \\
  -F "preset=${this.selectedVideoPreset}" \\
  -F "input_reference[]=@reference.png"`
      }
      if (this.isVideoModel) {
        return `curl -N -X POST "${this.guideEndpoint}" \\
  -H "Authorization: Bearer sk-你的密钥" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "${model}",
    "stream": true,
    "messages": [
      {"role": "user", "content": "霓虹雨夜街头，电影感慢镜头追拍"}
    ],
    "video_config": {
      "seconds": ${this.selectedVideoSeconds},
      "size": "${this.selectedVideoSize}",
      "resolution_name": "${this.selectedVideoResolution}",
      "preset": "${this.selectedVideoPreset}"
    }
  }'`
      }
      if (this.isImageModel) {
        return `curl -X POST "${this.guideEndpoint}" \\
  -H "Authorization: Bearer sk-你的密钥" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "${model}",
    "prompt": "生成一张电影感海报，主体突出，细节丰富",
    "response_format": "b64_json",
    "image_size": "${this.selectedImageSize}",
    "aspect_ratio": "${this.selectedAspectRatio}",
    "n": 1
  }'`
      }
      if (this.currentModelApiType === 'anthropic') {
        return `curl -X POST "${this.guideEndpoint}" \\
  -H "x-api-key: sk-你的密钥" \\
  -H "anthropic-version: 2023-06-01" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "${model}",
    "max_tokens": 1024,
    "messages": [
      {"role": "user", "content": "Hello!"}
    ]
  }'`
      }
      return `curl -X POST "${this.guideEndpoint}" \\
  -H "Authorization: Bearer sk-你的密钥" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "${model}",
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "Hello!"}
    ]
  }'`
    },
    guideNodeCode: function () {
      var model = this.currentModel || 'your-model'
      var base = this.relayBase
      if (this.isImageEditMode) {
        return `import fs from "node:fs";

const form = new FormData();
form.append("model", "${model}");
form.append("prompt", "把这张图片改成电影级赛博朋克风格");
form.append("response_format", "b64_json");
form.append("image_size", "${this.selectedImageSize}");
form.append("aspect_ratio", "${this.selectedAspectRatio}");
form.append("n", "1");
form.append(
  "image",
  new Blob([fs.readFileSync("input.png")], { type: "image/png" }),
  "input.png",
);

const response = await fetch("${base}/v1/image/edit", {
  method: "POST",
  headers: {
    "Authorization": "Bearer sk-你的密钥",
  },
  body: form,
});

const result = await response.json();
fs.writeFileSync("edited.png", Buffer.from(result.data[0].b64_json, "base64"));
console.log(result.usage);`
      }
      if (this.isVideoImageMode) {
        return `import fs from "node:fs";

const form = new FormData();
form.append("model", "${model}");
form.append("prompt", "让参考图中的主体自然运动，电影感镜头推进");
form.append("seconds", "${this.selectedVideoSeconds}");
form.append("size", "${this.selectedVideoSize}");
form.append("resolution_name", "${this.selectedVideoResolution}");
form.append("preset", "${this.selectedVideoPreset}");
form.append(
  "input_reference[]",
  new Blob([fs.readFileSync("reference.png")], { type: "image/png" }),
  "reference.png",
);

const response = await fetch("${base}/v1/created/video", {
  method: "POST",
  headers: { "Authorization": "Bearer sk-你的密钥" },
  body: form,
});

console.log(await response.json());`
      }
      if (this.isVideoModel) {
        return `const response = await fetch("${base}/v1/chat/completions", {
  method: "POST",
  headers: {
    "Authorization": "Bearer sk-你的密钥",
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    model: "${model}",
    stream: true,
    messages: [{ role: "user", content: "霓虹雨夜街头，电影感慢镜头追拍" }],
    video_config: {
      seconds: ${this.selectedVideoSeconds},
      size: "${this.selectedVideoSize}",
      resolution_name: "${this.selectedVideoResolution}",
      preset: "${this.selectedVideoPreset}",
    },
  }),
});

for await (const chunk of response.body) {
  process.stdout.write(new TextDecoder().decode(chunk));
}`
      }
      if (this.isImageModel) {
        return `import fs from "node:fs";

const response = await fetch("${base}/v1/images/generations", {
  method: "POST",
  headers: {
    "Authorization": "Bearer sk-你的密钥",
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    model: "${model}",
    prompt: "生成一张电影感海报，主体突出，细节丰富",
    response_format: "b64_json",
    image_size: "${this.selectedImageSize}",
    aspect_ratio: "${this.selectedAspectRatio}",
    n: 1,
  }),
});

const result = await response.json();
fs.writeFileSync("generated.png", Buffer.from(result.data[0].b64_json, "base64"));
console.log(result.usage);`
      }
      if (this.currentModelApiType === 'anthropic') {
        return `import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic({
  apiKey: "sk-你的密钥",
  baseURL: "${base}",
});

const message = await client.messages.create({
  model: "${model}",
  max_tokens: 1024,
  messages: [{ role: "user", content: "Hello!" }],
});
console.log(message.content[0].text);`
      }
      return `import OpenAI from "openai";

const client = new OpenAI({
  apiKey: "sk-你的密钥",
  baseURL: "${base}/v1",
});

const response = await client.chat.completions.create({
  model: "${model}",
  messages: [
    { role: "system", content: "You are a helpful assistant." },
    { role: "user", content: "Hello!" },
  ],
});
console.log(response.choices[0].message.content);`
    }
  },
  watch: {
    currentMessages: function () {
      this.$nextTick(this.scrollToBottom)
    },
    currentModel: function () {
      this.ensureImageOptionsForCurrentModel()
      this.ensureVideoOptionsForCurrentModel()
    },
    imageActionMode: function () {
      this.persistCurrentSessionImageOptions()
    },
    selectedImageSize: function () {
      this.persistCurrentSessionImageOptions()
    },
    selectedAspectRatio: function () {
      this.persistCurrentSessionImageOptions()
    },
    videoActionMode: function () {
      if (this.isVideoModel && !this.videoSecondsOptions.includes(this.selectedVideoSeconds)) {
        this.selectedVideoSeconds = this.videoSecondsOptions[0]
      }
      this.persistCurrentSessionVideoOptions()
    },
    selectedVideoSeconds: function () {
      this.persistCurrentSessionVideoOptions()
    },
    selectedVideoSize: function () {
      this.persistCurrentSessionVideoOptions()
    },
    selectedVideoResolution: function () {
      this.persistCurrentSessionVideoOptions()
    },
    selectedVideoPreset: function () {
      this.persistCurrentSessionVideoOptions()
    }
  },
  created: function () {
    this.loadSessions()
    this.loadModels()
    if (this.isAdmin) this.loadApiKey()
    this.loadBalance()
    this.loadSiteConfig()
    this.checkMobile()
    window.addEventListener('resize', this.checkMobile)
  },
    beforeDestroy: function () {
      window.removeEventListener('resize', this.checkMobile)
      if (this.abortController) {
        this.abortController.abort()
      }
      this.revokeRuntimeVideos()
  },
  methods: {
    formatCredit: function (value) {
      var num = Number(value || 0)
      if (!isFinite(num)) return '0'
      if (Math.abs(num - Math.round(num)) < 0.0001) {
        return String(Math.round(num))
      }
      return num.toFixed(3).replace(/\.?0+$/, '')
    },
    getStorageSessions: function () {
      return getSessions(this.storageNamespace)
    },
    refreshSessions: function () {
      this.sessions = this.getStorageSessions()
    },
    resolveModelMeta: function (modelName, channelId) {
      if (!modelName) return null
      var selectedChannelId = channelId
      if (selectedChannelId) {
        for (var i = 0; i < this.channelList.length; i++) {
          var channel = this.channelList[i]
          if (channel.channel_id === selectedChannelId) {
            for (var j = 0; j < channel.models.length; j++) {
              if (channel.models[j].model_name === modelName) {
                return channel.models[j]
              }
            }
          }
        }
      }
      for (var k = 0; k < this.modelList.length; k++) {
        if (this.modelList[k].model_name === modelName) {
          return this.modelList[k]
        }
      }
      return null
    },
    getEnabledImageResolutionRules: function (meta) {
      var rules = Array.isArray(meta && meta.image_resolution_rules) ? meta.image_resolution_rules : []
      return rules
        .filter(function (item) {
          return Number(item.enabled) === 1
        })
        .sort(function (a, b) {
          return Number(a.sort_order || 0) - Number(b.sort_order || 0)
        })
    },
    getDefaultImageSize: function (meta) {
      var rules = this.getEnabledImageResolutionRules(meta)
      if (rules.length > 0) {
        var defaultRule = rules.find(function (item) {
          return Number(item.is_default) === 1
        }) || rules[0]
        if (defaultRule && defaultRule.resolution_code) {
          return defaultRule.resolution_code
        }
      }
      var capabilities = Array.isArray(meta && meta.image_size_capabilities) ? meta.image_size_capabilities : []
      if (capabilities.length > 0) {
        return capabilities[0]
      }
      return '1K'
    },
    ensureImageOptionsForCurrentModel: function () {
      if (!this.isImageModel) {
        this.imageActionMode = 'generate'
        return
      }
      var sessionOptions = this.currentSession && this.currentSession.imageOptions ? this.currentSession.imageOptions : {}
      var sizeOptions = this.currentImageSizeOptions
      var nextSize = sessionOptions.size || this.selectedImageSize
      if (sizeOptions.indexOf(nextSize) === -1) {
        nextSize = this.getDefaultImageSize(this.currentModelMeta)
      }
      this.selectedImageSize = nextSize
      this.selectedAspectRatio = sessionOptions.aspectRatio || this.selectedAspectRatio || '1:1'
      if (DEFAULT_ASPECT_RATIOS.indexOf(this.selectedAspectRatio) === -1) {
        this.selectedAspectRatio = '1:1'
      }
      var nextMode = sessionOptions.mode || this.imageActionMode || 'generate'
      if (!this.supportsImageEdit || nextMode !== 'edit') {
        nextMode = 'generate'
      }
      this.imageActionMode = nextMode
      this.persistCurrentSessionImageOptions()
    },
    ensureVideoOptionsForCurrentModel: function () {
      if (!this.isVideoModel) {
        this.videoActionMode = 'text'
        return
      }
      var sessionOptions = this.currentSession && this.currentSession.videoOptions ? this.currentSession.videoOptions : {}
      this.videoActionMode = this.videoCapabilities.supports_text_to_video === false ||
        (sessionOptions.mode === 'image' && this.videoCapabilities.supports_image_to_video !== false) ? 'image' : 'text'
      var sizeOptions = this.videoSizeOptions
      var nextSize = sessionOptions.size || this.selectedVideoSize || '1792x1024'
      if (sizeOptions.indexOf(nextSize) === -1) {
        nextSize = sizeOptions[0] || '1792x1024'
      }
      this.selectedVideoSize = nextSize
      this.selectedVideoSeconds = Number(sessionOptions.seconds || this.selectedVideoSeconds || 10)
      if (this.videoSecondsOptions.indexOf(this.selectedVideoSeconds) === -1) {
        this.selectedVideoSeconds = this.videoSecondsOptions.indexOf(15) !== -1 ? 15 : (this.videoSecondsOptions[0] || 10)
      }
      this.selectedVideoResolution = sessionOptions.resolution || this.selectedVideoResolution || '720p'
      if (VIDEO_RESOLUTION_OPTIONS.indexOf(this.selectedVideoResolution) === -1) {
        this.selectedVideoResolution = '720p'
      }
      this.selectedVideoPreset = sessionOptions.preset || this.selectedVideoPreset || 'normal'
      if (VIDEO_PRESET_OPTIONS.indexOf(this.selectedVideoPreset) === -1) {
        this.selectedVideoPreset = 'normal'
      }
      this.persistCurrentSessionVideoOptions()
    },
    persistCurrentSessionImageOptions: function () {
      if (!this.currentSession || !this.isImageModel) return
      this.currentSession.imageOptions = {
        size: this.selectedImageSize,
        aspectRatio: this.selectedAspectRatio,
        mode: this.imageActionMode
      }
      saveSession(this.currentSession, this.storageNamespace)
      this.refreshSessions()
    },
    persistCurrentSessionVideoOptions: function () {
      if (!this.currentSession || !this.isVideoModel) return
      this.currentSession.videoOptions = {
        mode: this.videoActionMode,
        seconds: this.selectedVideoSeconds,
        size: this.selectedVideoSize,
        resolution: this.selectedVideoResolution,
        preset: this.selectedVideoPreset
      }
      saveSession(this.currentSession, this.storageNamespace)
      this.refreshSessions()
    },
    ensureCurrentSession: function () {
      if (this.currentSession) {
        return this.currentSession
      }
      var session = createSession({
        model: this.currentModel,
        groupId: this.currentGroupId,
        channelId: this.currentChannelId,
        imageOptions: {
          size: this.selectedImageSize,
          aspectRatio: this.selectedAspectRatio,
          mode: this.imageActionMode
        },
        videoOptions: {
          mode: this.videoActionMode,
          seconds: this.selectedVideoSeconds,
          size: this.selectedVideoSize,
          resolution: this.selectedVideoResolution,
          preset: this.selectedVideoPreset
        }
      }, this.storageNamespace)
      this.refreshSessions()
      this.currentSessionId = session.id
      return this.currentSession || session
    },
    // ============ Data Loading ============
    loadSessions: function () {
      this.sessions = this.getStorageSessions()
      // Auto-select first session or create new
      if (this.sessions.length > 0) {
        this.currentSessionId = this.sessions[0].id
        this.currentModel = this.sessions[0].model || ''
        this.currentGroupId = this.sessions[0].groupId || null
        this.currentChannelId = this.sessions[0].channelId || null
        if (this.sessions[0].imageOptions) {
          this.selectedImageSize = this.sessions[0].imageOptions.size || this.selectedImageSize
          this.selectedAspectRatio = this.sessions[0].imageOptions.aspectRatio || this.selectedAspectRatio
          this.imageActionMode = this.sessions[0].imageOptions.mode || this.imageActionMode
        }
        if (this.sessions[0].videoOptions) {
          this.videoActionMode = this.sessions[0].videoOptions.mode || this.videoActionMode
          this.selectedVideoSeconds = Number(this.sessions[0].videoOptions.seconds || this.selectedVideoSeconds)
          this.selectedVideoSize = this.sessions[0].videoOptions.size || this.selectedVideoSize
          this.selectedVideoResolution = this.sessions[0].videoOptions.resolution || this.selectedVideoResolution
          this.selectedVideoPreset = this.sessions[0].videoOptions.preset || this.selectedVideoPreset
        }
        this.hydrateSessionImages(this.sessions[0])
        this.hydrateSessionVideos(this.sessions[0])
      }
    },

    loadModels: function () {
      var self = this
      if (this.isAdmin) {
        // Admin: load channels + models
        getChannelsModels().then(function (res) {
          self.channelList = res.data || []
          // Also build a flat model list (deduplicated)
          var modelMap = {}
          self.channelList.forEach(function (ch) {
            ch.models.forEach(function (m) {
              if (!modelMap[m.model_name]) {
                modelMap[m.model_name] = m
              }
            })
          })
          self.modelList = Object.values(modelMap)
          // Auto-select first model if none selected
          if (!self.currentModel && self.modelList.length > 0) {
            self.currentModel = self.modelList[0].model_name
          }
          self.ensureImageOptionsForCurrentModel()
          self.ensureVideoOptionsForCurrentModel()
        }).catch(function () {
          // Fallback to user models API
          self.loadUserModels()
        })
      } else {
        this.loadChatCatalog()
      }
    },

    loadUserModels: function () {
      var self = this
      getChatModels().then(function (res) {
        self.modelList = res.data || []
        if (!self.currentModel && self.modelList.length > 0) {
          self.currentModel = self.modelList[0].model_name
        }
        self.ensureImageOptionsForCurrentModel()
        self.ensureVideoOptionsForCurrentModel()
      }).catch(function (err) {
        console.error('Failed to load models:', err)
      })
    },

    loadApiKey: function () {
      var self = this
      prepareUserApiKey({
        user: getUser(),
        isAdmin: this.isAdmin,
        storageKey: this.apiKeyStorageKey,
        keyName: this.isAdmin ? 'Admin Chat Auto' : 'Chat Auto'
      }).then(function (fullKey) {
        self.apiKey = fullKey || ''
        self.hydrateSessionVideos(self.currentSession)
      }).catch(function (err) {
        console.error('Failed to load API keys:', err)
        if (!self.isAdmin) {
          self.$notification.warning({
            message: '无法获取 API Key',
            description: '请前往 "API 密钥" 页面手动创建一个 API Key'
          })
        }
      })
    },

    loadBalance: function () {
      var self = this
      getBalance().then(function (res) {
        var data = res.data || {}
        self.imageCreditBalance = Number(data.image_credit_balance || 0)
      }).catch(function (err) {
        console.error('Failed to load balance:', err)
      })
    },

    // ============ Session Management ============
    handleNewSession: function () {
      if (this.chatBusy) return
      this.clearEditImage()
      this.clearVideoReference()
      var session = createSession({
        model: this.currentModel,
        groupId: this.currentGroupId,
        channelId: this.currentChannelId,
        imageOptions: {
          size: this.selectedImageSize,
          aspectRatio: this.selectedAspectRatio,
          mode: this.imageActionMode
        },
        videoOptions: {
          mode: this.videoActionMode,
          seconds: this.selectedVideoSeconds,
          size: this.selectedVideoSize,
          resolution: this.selectedVideoResolution,
          preset: this.selectedVideoPreset
        }
      }, this.storageNamespace)
      this.refreshSessions()
      this.currentSessionId = session.id
      this.runtimeImageMap = {}
      this.errorMsg = ''
      this.$nextTick(function () {
        if (this.$refs.chatInput) {
          this.$refs.chatInput.focus()
        }
      }.bind(this))
    },

    handleSelectSession: function (id) {
      if (this.chatBusy) return
      this.clearEditImage()
      this.clearVideoReference()
      this.currentSessionId = id
      this.errorMsg = ''
      var session = this.sessions.find(function (s) { return s.id === id })
      if (session) {
        this.currentModel = session.model || this.currentModel
        this.currentChannelId = session.channelId || null
        this.restoreChatGroup(session.groupId)
        if (session.imageOptions) {
          this.selectedImageSize = session.imageOptions.size || this.selectedImageSize
          this.selectedAspectRatio = session.imageOptions.aspectRatio || this.selectedAspectRatio
          this.imageActionMode = session.imageOptions.mode || this.imageActionMode
        } else {
          this.ensureImageOptionsForCurrentModel()
        }
        if (session.videoOptions) {
          this.videoActionMode = session.videoOptions.mode || this.videoActionMode
          this.selectedVideoSeconds = Number(session.videoOptions.seconds || this.selectedVideoSeconds)
          this.selectedVideoSize = session.videoOptions.size || this.selectedVideoSize
          this.selectedVideoResolution = session.videoOptions.resolution || this.selectedVideoResolution
          this.selectedVideoPreset = session.videoOptions.preset || this.selectedVideoPreset
        } else {
          this.ensureVideoOptionsForCurrentModel()
        }
        this.hydrateSessionImages(session)
        this.hydrateSessionVideos(session)
      }
    },

    handleDeleteSession: function (id) {
      if (this.chatBusy) return
      var target = this.sessions.find(function (s) { return s.id === id })
      if (target) {
        this.dropRuntimeImages(collectSessionImageCacheKeys(target))
      }
      deleteSession(id, this.storageNamespace)
      this.refreshSessions()
      if (this.currentSessionId === id) {
        this.currentSessionId = this.sessions.length > 0 ? this.sessions[0].id : ''
        if (this.currentSessionId) {
          var nextSession = this.sessions.find(function (s) { return s.id === this.currentSessionId }.bind(this))
          this.handleSelectSession(nextSession.id)
        }
      }
    },

    handleClearAll: function () {
      if (this.chatBusy) return
      clearAll(this.storageNamespace)
      this.sessions = []
      this.currentSessionId = ''
      this.runtimeImageMap = {}
      this.revokeRuntimeVideos()
      this.runtimeVideoMap = {}
    },

    // ============ Model & Channel ============
    handleModelChangeEvent: function (model) {
      if (this.chatBusy) return
      const previousGroup = this.currentModel === model ? this.currentGroupId : null
      this.currentModel = model
      this.errorMsg = ''
      this.restoreChatGroup(previousGroup)
      if (!this.supportsImageEdit) {
        this.clearEditImage()
      }
      if (!this.isVideoModel) {
        this.clearVideoReference()
      }
      if (this.currentSession) {
        this.currentSession.model = model
        this.currentSession.groupId = this.currentGroupId
        saveSession(this.currentSession, this.storageNamespace)
        this.refreshSessions()
      }
    },

    handleChannelChangeEvent: function (channelId) {
      this.currentChannelId = channelId
      if (this.currentSession) {
        this.currentSession.channelId = channelId
        saveSession(this.currentSession, this.storageNamespace)
        this.refreshSessions()
      }
    },

    // ============ Send Message ============
    handleKeydown: function (e) {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault()
        if (this.canSend) {
          this.handleSend()
        }
      }
    },
    triggerEditImagePick: function () {
      if (this.$refs.editImageInput) {
        this.$refs.editImageInput.click()
      }
    },
    handleEditImageSelected: function (event) {
      var files = event && event.target && event.target.files
      var file = files && files[0]
      if (!file) return
      if (file.type && file.type.indexOf('image/') !== 0) {
        this.$message.error('请上传图片文件')
        this.clearEditImage()
        return
      }

      var self = this
      var reader = new FileReader()
      reader.onload = function (loadEvent) {
        self.editImageFile = file
        self.editImageName = file.name || 'upload.png'
        self.editImagePreviewUrl = loadEvent && loadEvent.target ? loadEvent.target.result : ''
      }
      reader.onerror = function () {
        self.$message.error('图片读取失败，请重新上传')
        self.clearEditImage()
      }
      reader.readAsDataURL(file)
    },
    clearEditImage: function () {
      this.editImageFile = null
      this.editImagePreviewUrl = ''
      this.editImageName = ''
      if (this.$refs.editImageInput) {
        this.$refs.editImageInput.value = ''
      }
    },
    triggerVideoReferencePick: function () {
      if (this.$refs.videoReferenceInput) {
        this.$refs.videoReferenceInput.click()
      }
    },
    handleVideoReferenceSelected: function (event) {
      var files = event && event.target && event.target.files
      var file = files && files[0]
      if (!file) return
      if (file.type && file.type.indexOf('image/') !== 0) {
        this.$message.error('请上传图片文件')
        this.clearVideoReference()
        return
      }
      var self = this
      var reader = new FileReader()
      reader.onload = function (loadEvent) {
        self.videoReferenceFile = file
        self.videoReferenceName = file.name || 'reference.png'
        self.videoReferencePreviewUrl = loadEvent && loadEvent.target ? loadEvent.target.result : ''
      }
      reader.onerror = function () {
        self.$message.error('图片读取失败，请重新上传')
        self.clearVideoReference()
      }
      reader.readAsDataURL(file)
    },
    clearVideoReference: function () {
      this.videoReferenceFile = null
      this.videoReferencePreviewUrl = ''
      this.videoReferenceName = ''
      if (this.$refs.videoReferenceInput) {
        this.$refs.videoReferenceInput.value = ''
      }
    },
    createRuntimeImageCacheKey: function (prefix, index) {
      return (prefix || 'img') + '_' + String(Date.now()) + '_' + String(index || 0)
    },
    buildImageResultItems: function (currentSession, data) {
      var images = []
      var cacheTasks = []
      for (var i = 0; i < data.length; i++) {
        var item = data[i] || {}
        if (!item.b64_json) continue
        var cacheKey = currentSession.id + '_' + this.createRuntimeImageCacheKey('result', i)
        var dataUrl = 'data:' + (item.mime_type || 'image/png') + ';base64,' + item.b64_json
        this.$set(
          this.runtimeImageMap,
          cacheKey,
          dataUrl
        )
        cacheTasks.push(saveImageCache(cacheKey, dataUrl))
        images.push({
          cacheKey: cacheKey,
          mimeType: item.mime_type || 'image/png'
        })
      }
      return Promise.all(cacheTasks).then(function () {
        return images
      })
    },

    handleSend: function () {
      if (!this.canSend) return
      this.rememberChatRoute()
      if (this.isImageModel) {
        if (this.isImageEditMode) {
          this.handleEditImage()
          return
        }
        this.handleGenerateImage()
        return
      }
      if (this.isVideoModel) {
        this.handleGenerateVideo()
        return
      }

      var text = this.inputText.trim()
      this.inputText = ''
      this.errorMsg = ''

      var sessionForSend = this.ensureCurrentSession()

      // Add user message
      var userMsg = {
        role: 'user',
        content: text,
        timestamp: Date.now()
      }
      sessionForSend.messages.push(userMsg)
      sessionForSend.updatedAt = Date.now()

      // Auto title from first message
      if (sessionForSend.messages.length === 1) {
        autoTitle(sessionForSend)
      }

      saveSession(sessionForSend, this.storageNamespace)
      this.refreshSessions()

      // Add empty assistant message for streaming
      var assistantMsg = {
        role: 'assistant',
        content: '',
        timestamp: Date.now()
      }
      sessionForSend.messages.push(assistantMsg)

      // Start streaming
      this.streaming = true
      this.streamingText = ''
      var self = this
      var currentSession = sessionForSend

      // Build messages for API (exclude empty assistant message)
      var apiMessages = currentSession.messages
        .filter(function (m) { return m.content })
        .map(function (m) {
          return { role: m.role, content: m.content }
        })

      self.abortController = streamChat({
        apiKey: self.apiKey,
        siteHeaders: self.isAdmin ? null : self.chatHeaders(),
        groupId: self.currentGroupId,
        model: self.currentModel,
        apiType: self.currentModelApiType,
        messages: apiMessages,
        onMessage: function (delta) {
          // Update reactive streamingText for real-time rendering
          self.streamingText += delta
        },
        onDone: function (fullText) {
          // Write final text back to session
          var msgs = currentSession.messages
          var lastMsg = msgs[msgs.length - 1]
          if (lastMsg && lastMsg.role === 'assistant') {
            lastMsg.content = fullText
          }
          self.streaming = false
          self.streamingText = ''
          self.abortController = null
          currentSession.updatedAt = Date.now()
          saveSession(currentSession, self.storageNamespace)
          self.refreshSessions()
        },
        onError: function (err) {
          // If we got partial text, keep it
          var msgs = currentSession.messages
          var lastMsg = msgs[msgs.length - 1]
          if (lastMsg && lastMsg.role === 'assistant') {
            if (self.streamingText) {
              lastMsg.content = self.streamingText
            } else {
              msgs.pop()
            }
          }
          self.streaming = false
          self.streamingText = ''
          self.abortController = null
          self.errorMsg = err.message || '请求失败，请重试'
          saveSession(currentSession, self.storageNamespace)
          self.refreshSessions()
        }
      })
    },
    handleGenerateImage: function () {
      if (!this.canSend) return

      var prompt = this.inputText.trim()
      var currentSession = this.ensureCurrentSession()
      var self = this
      this.inputText = ''
      this.errorMsg = ''

      currentSession.messages.push({
        role: 'user',
        content: prompt,
        timestamp: Date.now(),
        requestKind: 'image_generation'
      })
      currentSession.updatedAt = Date.now()
      if (currentSession.messages.length === 1) {
        autoTitle(currentSession)
      }
      currentSession.messages.push({
        role: 'assistant',
        kind: 'image_generating',
        content: '正在生成图片，可能需要数分钟...',
        timestamp: Date.now(),
        images: [],
        meta: {
          aspectRatio: this.selectedAspectRatio
        }
      })
      saveSession(currentSession, this.storageNamespace)
      this.refreshSessions()

      this.imageGenerating = true
      this.sendImageRequest(prompt).then(function (result) {
        var usage = result.usage || {}
        var data = Array.isArray(result.data) ? result.data : []
        return self.buildImageResultItems(currentSession, data).then(function (images) {
          var chargedCredits = Number(
            usage.image_credits_charged !== undefined
              ? usage.image_credits_charged
              : self.currentImageCreditCost
          )
          var lastMsg = currentSession.messages[currentSession.messages.length - 1]
          if (lastMsg && lastMsg.role === 'assistant') {
            lastMsg.kind = 'image_result'
            lastMsg.content = '已生成 ' + String(images.length || data.length || 1) + ' 张图片'
            self.$set(lastMsg, 'images', images)
            lastMsg.meta = {
              model: result.model || self.currentModel,
              prompt: prompt,
              requestType: 'image_generation',
              imageSize: usage.image_size || self.selectedImageSize,
              aspectRatio: self.selectedAspectRatio,
              imageCreditsCharged: chargedCredits
            }
          }

          self.imageGenerating = false
          currentSession.updatedAt = Date.now()
          saveSession(currentSession, self.storageNamespace)
          self.refreshSessions()
          self.imageCreditBalance = Math.max(0, Number(self.imageCreditBalance || 0) - chargedCredits)
          self.loadBalance()
        })
      }).catch(function (err) {
        var lastMsg = currentSession.messages[currentSession.messages.length - 1]
        if (lastMsg && lastMsg.role === 'assistant') {
          currentSession.messages.pop()
        }
        self.imageGenerating = false
        self.errorMsg = err.message || '生图失败，请稍后重试'
        currentSession.updatedAt = Date.now()
        saveSession(currentSession, self.storageNamespace)
        self.refreshSessions()
      })
    },
    handleEditImage: function () {
      if (!this.canSend || !this.editImageFile || !this.editImagePreviewUrl) return

      var prompt = this.inputText.trim()
      var currentSession = this.ensureCurrentSession()
      var self = this
      var requestImageFile = this.editImageFile
      var requestImageName = this.editImageName || (requestImageFile && requestImageFile.name) || 'upload.png'
      var requestImagePreviewUrl = this.editImagePreviewUrl
      var sourceImageName = requestImageName
      this.inputText = ''
      this.errorMsg = ''

      if (!requestImageFile || !requestImagePreviewUrl) {
        this.errorMsg = '待编辑图片不存在，请重新上传'
        return
      }

      var sourceCacheKey = currentSession.id + '_' + this.createRuntimeImageCacheKey('source', 0)
      this.$set(this.runtimeImageMap, sourceCacheKey, requestImagePreviewUrl)
      saveImageCache(sourceCacheKey, requestImagePreviewUrl)
      this.clearEditImage()

      currentSession.messages.push({
        role: 'user',
        content: prompt,
        timestamp: Date.now(),
        requestKind: 'image_edit',
        localImageCacheKey: sourceCacheKey,
        localImageName: sourceImageName
      })
      currentSession.updatedAt = Date.now()
      if (currentSession.messages.length === 1) {
        autoTitle(currentSession)
      }
      currentSession.messages.push({
        role: 'assistant',
        kind: 'image_generating',
        content: '正在编辑图片，可能需要数分钟...',
        timestamp: Date.now(),
        images: [],
        meta: {
          aspectRatio: this.selectedAspectRatio,
          sourceImageCacheKey: sourceCacheKey
        }
      })
      saveSession(currentSession, this.storageNamespace)
      this.refreshSessions()

      this.imageGenerating = true
      this.sendEditImageRequest(prompt, requestImageFile, requestImageName).then(function (result) {
        var usage = result.usage || {}
        var data = Array.isArray(result.data) ? result.data : []
        return self.buildImageResultItems(currentSession, data).then(function (images) {
          var chargedCredits = Number(
            usage.image_credits_charged !== undefined
              ? usage.image_credits_charged
              : self.currentImageCreditCost
          )
          var lastMsg = currentSession.messages[currentSession.messages.length - 1]
          if (lastMsg && lastMsg.role === 'assistant') {
            lastMsg.kind = 'image_result'
            lastMsg.content = '已完成图片编辑'
            self.$set(lastMsg, 'images', images)
            lastMsg.meta = {
              model: result.model || self.currentModel,
              prompt: prompt,
              requestType: 'image_edit',
              imageSize: usage.image_size || self.selectedImageSize,
              aspectRatio: self.selectedAspectRatio,
              imageCreditsCharged: chargedCredits,
              sourceImageCacheKey: sourceCacheKey,
              sourceImageName: sourceImageName
            }
          }

          self.imageGenerating = false
          currentSession.updatedAt = Date.now()
          saveSession(currentSession, self.storageNamespace)
          self.refreshSessions()
          self.imageCreditBalance = Math.max(0, Number(self.imageCreditBalance || 0) - chargedCredits)
          self.loadBalance()
        })
      }).catch(function (err) {
        var lastMsg = currentSession.messages[currentSession.messages.length - 1]
        if (lastMsg && lastMsg.role === 'assistant') {
          currentSession.messages.pop()
        }
        self.imageGenerating = false
        self.errorMsg = err.message || '图片编辑失败，请稍后重试'
        currentSession.updatedAt = Date.now()
        saveSession(currentSession, self.storageNamespace)
        self.refreshSessions()
      })
    },
    sendImageRequest: function (prompt) {
      var self = this
      var controller = typeof AbortController !== 'undefined' ? new AbortController() : null
      var timeoutId = null
      if (controller) {
        timeoutId = setTimeout(function () {
          controller.abort()
        }, IMAGE_REQUEST_TIMEOUT_MS)
      }

      var headers = {
        'Content-Type': 'application/json',
        ...this.chatHeaders()
      }
      if (this.isAdmin && this.currentChannelId) {
        headers['X-Channel-Id'] = String(this.currentChannelId)
      }

      var payload = {
        model: this.currentModel,
        prompt: prompt,
        response_format: 'b64_json',
        image_size: this.selectedImageSize,
        aspect_ratio: this.selectedAspectRatio,
        n: 1
      }

      return fetch(this.chatMediaUrl('images/generations'), {
        method: 'POST',
        headers: headers,
        body: JSON.stringify(payload),
        signal: controller ? controller.signal : undefined
      }).then(function (response) {
        if (timeoutId) clearTimeout(timeoutId)
        if (!response.ok) {
          return response.text().then(function (text) {
            var errMsg = '生图请求失败 (' + response.status + ')'
            try {
              var parsed = JSON.parse(text)
              errMsg = (parsed.error && parsed.error.message) || parsed.message || parsed.detail || errMsg
            } catch (e) {
              // Ignore non-JSON error bodies and surface the fallback message.
            }
            throw new Error(errMsg)
          })
        }
        return response.json()
      }).catch(function (err) {
        if (timeoutId) clearTimeout(timeoutId)
        if (err && err.name === 'AbortError') {
          throw new Error('生图等待超过 10 分钟，请稍后重试')
        }
        if (err && err.message === 'Failed to fetch') {
          throw new Error('生图请求连接失败，请检查网络、API 服务或代理超时配置')
        }
        throw err
      }).then(function (result) {
        if (!result || !Array.isArray(result.data) || result.data.length === 0) {
          throw new Error('生图结果为空，请稍后重试')
        }
        return result
      }).catch(function (err) {
        self.loadBalance()
        throw err
      })
    },
    sendEditImageRequest: function (prompt, imageFile, imageName) {
      var self = this
      var controller = typeof AbortController !== 'undefined' ? new AbortController() : null
      var timeoutId = null
      if (controller) {
        timeoutId = setTimeout(function () {
          controller.abort()
        }, IMAGE_REQUEST_TIMEOUT_MS)
      }

      if (!imageFile) {
        return Promise.reject(new Error('待编辑图片不存在，请重新上传'))
      }

      var headers = this.chatHeaders()
      if (this.isAdmin && this.currentChannelId) {
        headers['X-Channel-Id'] = String(this.currentChannelId)
      }

      var formData = new FormData()
      formData.append('model', this.currentModel)
      formData.append('prompt', prompt)
      formData.append('response_format', 'b64_json')
      formData.append('image_size', this.selectedImageSize)
      formData.append('aspect_ratio', this.selectedAspectRatio)
      formData.append('n', '1')
      formData.append('image', imageFile, imageName || imageFile.name || 'upload.png')

      return fetch(this.chatMediaUrl('images/edits'), {
        method: 'POST',
        headers: headers,
        body: formData,
        signal: controller ? controller.signal : undefined
      }).then(function (response) {
        if (timeoutId) clearTimeout(timeoutId)
        if (!response.ok) {
          return response.text().then(function (text) {
            var errMsg = '图片编辑请求失败 (' + response.status + ')'
            try {
              var parsed = JSON.parse(text)
              errMsg = (parsed.error && parsed.error.message) || parsed.message || parsed.detail || errMsg
            } catch (e) {
              // Ignore non-JSON error bodies and surface the fallback message.
            }
            throw new Error(errMsg)
          })
        }
        return response.json()
      }).catch(function (err) {
        if (timeoutId) clearTimeout(timeoutId)
        if (err && err.name === 'AbortError') {
          throw new Error('图片编辑等待超过 10 分钟，请稍后重试')
        }
        if (err && err.message === 'Failed to fetch') {
          throw new Error('图片编辑请求连接失败，请检查网络、API 服务或代理超时配置')
        }
        throw err
      }).then(function (result) {
        if (!result || !Array.isArray(result.data) || result.data.length === 0) {
          throw new Error('图片编辑结果为空，请稍后重试')
        }
        return result
      }).catch(function (err) {
        self.loadBalance()
        throw err
      })
    },
    handleGenerateVideo: function () {
      if (!this.canSend) return
      if (this.isVideoImageMode) {
        this.handleGenerateImageToVideo()
        return
      }
      this.handleGenerateTextToVideo()
    },
    pushVideoGenerationMessages: function (prompt, sourceCacheKey, sourceName) {
      var currentSession = this.ensureCurrentSession()
      currentSession.messages.push({
        role: 'user',
        content: prompt,
        timestamp: Date.now(),
        requestKind: this.isVideoImageMode ? 'image_to_video' : 'text_to_video',
        localImageCacheKey: sourceCacheKey || '',
        localImageName: sourceName || ''
      })
      currentSession.updatedAt = Date.now()
      if (currentSession.messages.length === 1) {
        autoTitle(currentSession)
      }
      currentSession.messages.push({
        role: 'assistant',
        kind: 'video_generating',
        content: '正在生成视频...',
        timestamp: Date.now(),
        videos: [],
        meta: {
          model: this.currentModel,
          prompt: prompt,
          requestType: this.isVideoImageMode ? 'image_to_video' : 'text_to_video',
          seconds: this.selectedVideoSeconds,
          size: this.selectedVideoSize,
          resolution: this.selectedVideoResolution,
          preset: this.selectedVideoPreset,
          sourceImageCacheKey: sourceCacheKey || '',
          sourceImageName: sourceName || ''
        }
      })
      saveSession(currentSession, this.storageNamespace)
      this.refreshSessions()
      return currentSession
    },
    handleGenerateTextToVideo: function () {
      var prompt = this.inputText.trim()
      var currentSession = this.pushVideoGenerationMessages(prompt)
      var self = this
      this.inputText = ''
      this.errorMsg = ''
      this.videoGenerating = true
      this.sendTextToVideoRequest(prompt).then(function (result) {
        var videoUrl = result.content_url ? self.runtimeRelayBase + result.content_url : ''
        return self.resolveVideoDisplayUrl(videoUrl).then(function (displayUrl) {
          self.finishVideoResult(currentSession, {
            prompt: prompt,
            text: '视频已生成完成',
            url: displayUrl || videoUrl,
            contentUrl: videoUrl,
            videoCacheKey: videoUrl,
            usage: result.usage || {},
            videoId: result.id || ''
          })
        })
      }).catch(function (err) {
        self.failVideoResult(currentSession, err && err.message ? err.message : '视频生成失败，请稍后重试')
      })
    },
    handleGenerateImageToVideo: function () {
      if (!this.videoReferenceFile || !this.videoReferencePreviewUrl) return
      var prompt = this.inputText.trim()
      var currentSession = this.ensureCurrentSession()
      var sourceCacheKey = currentSession.id + '_' + this.createRuntimeImageCacheKey('video_source', 0)
      var sourceName = this.videoReferenceName || 'reference.png'
      this.$set(this.runtimeImageMap, sourceCacheKey, this.videoReferencePreviewUrl)
      saveImageCache(sourceCacheKey, this.videoReferencePreviewUrl)
      var imageFile = this.videoReferenceFile
      var imageName = this.videoReferenceName
      this.clearVideoReference()
      currentSession = this.pushVideoGenerationMessages(prompt, sourceCacheKey, sourceName)
      var self = this
      this.inputText = ''
      this.errorMsg = ''
      this.videoGenerating = true
      this.sendImageToVideoRequest(prompt, imageFile, imageName).then(function (result) {
        var videoUrl = result.content_url ? self.runtimeRelayBase + result.content_url : ''
        return self.resolveVideoDisplayUrl(videoUrl).then(function (displayUrl) {
          self.finishVideoResult(currentSession, {
            prompt: prompt,
            text: '视频已生成完成',
            url: displayUrl || videoUrl,
            contentUrl: videoUrl,
            videoCacheKey: videoUrl,
            usage: result.usage || {},
            videoId: result.id || ''
          })
        })
      }).catch(function (err) {
        self.failVideoResult(currentSession, err && err.message ? err.message : '视频生成失败，请稍后重试')
      })
    },
    buildVideoConfig: function () {
      return {
        seconds: this.selectedVideoSeconds,
        size: this.selectedVideoSize,
        resolution_name: this.selectedVideoResolution,
        preset: this.selectedVideoPreset
      }
    },
    finishVideoResult: function (currentSession, payload) {
      var usage = payload.usage || {}
      var chargedCredits = Number(
        usage.image_credits_charged !== undefined
          ? usage.image_credits_charged
          : this.currentVideoCreditCost
      )
      var lastMsg = currentSession.messages[currentSession.messages.length - 1]
      if (lastMsg && lastMsg.role === 'assistant') {
        lastMsg.kind = 'video_result'
        lastMsg.content = payload.text || '视频已生成完成'
        this.$set(lastMsg, 'videos', [{
          url: payload.url || '',
          contentUrl: payload.contentUrl || '',
          videoCacheKey: payload.videoCacheKey || payload.contentUrl || '',
          videoId: payload.videoId || '',
          mimeType: 'video/mp4'
        }])
        lastMsg.meta = Object.assign({}, lastMsg.meta || {}, {
          imageCreditsCharged: chargedCredits
        })
      }
      this.videoGenerating = false
      this.abortController = null
      currentSession.updatedAt = Date.now()
      saveSession(currentSession, this.storageNamespace)
      this.refreshSessions()
      this.imageCreditBalance = Math.max(0, Number(this.imageCreditBalance || 0) - chargedCredits)
      this.loadBalance()
    },
    failVideoResult: function (currentSession, message) {
      var lastMsg = currentSession.messages[currentSession.messages.length - 1]
      if (lastMsg && lastMsg.role === 'assistant') {
        currentSession.messages.pop()
      }
      this.videoGenerating = false
      this.abortController = null
      this.errorMsg = message
      currentSession.updatedAt = Date.now()
      saveSession(currentSession, this.storageNamespace)
      this.refreshSessions()
      this.loadBalance()
    },
    extractVideoUrl: function (text) {
      var match = String(text || '').match(/https?:\/\/[^\s)>"]+\.(?:mp4|mov|webm)(?:\?[^\s)>"]*)?/i)
      if (match) return match[0]
      match = String(text || '').match(/https?:\/\/[^\s)>"]+/i)
      return match ? match[0] : ''
    },
    sendImageToVideoRequest: function (prompt, imageFile, imageName) {
      var controller = typeof AbortController !== 'undefined' ? new AbortController() : null
      var timeoutId = null
      if (controller) {
        timeoutId = setTimeout(function () {
          controller.abort()
        }, VIDEO_REQUEST_TIMEOUT_MS)
      }
      var headers = this.chatHeaders()
      if (this.isAdmin && this.currentChannelId) {
        headers['X-Channel-Id'] = String(this.currentChannelId)
      }
      var formData = new FormData()
      formData.append('model', this.currentModel)
      formData.append('prompt', prompt)
      formData.append('seconds', String(this.selectedVideoSeconds))
      formData.append('size', this.selectedVideoSize)
      formData.append('resolution_name', this.selectedVideoResolution)
      formData.append('preset', this.selectedVideoPreset)
      formData.append('input_reference[]', imageFile, imageName || imageFile.name || 'reference.png')

      return fetch(this.chatMediaUrl('created/video'), {
        method: 'POST',
        headers: headers,
        body: formData,
        signal: controller ? controller.signal : undefined
      }).then(function (response) {
        if (timeoutId) clearTimeout(timeoutId)
        if (!response.ok) {
          return response.text().then(function (text) {
            var errMsg = '视频生成请求失败 (' + response.status + ')'
            try {
              var parsed = JSON.parse(text)
              errMsg = (parsed.error && parsed.error.message) || parsed.message || parsed.detail || errMsg
            } catch (e) {
              // Ignore non-JSON error bodies and surface the fallback message.
            }
            throw new Error(errMsg)
          })
        }
        return response.json()
      }).catch(function (err) {
        if (timeoutId) clearTimeout(timeoutId)
        if (err && err.name === 'AbortError') {
          throw new Error('视频生成超时，请稍后在任务接口查询')
        }
        throw err
      })
    },
    sendTextToVideoRequest: function (prompt) {
      var controller = typeof AbortController !== 'undefined' ? new AbortController() : null
      var timeoutId = null
      if (controller) {
        timeoutId = setTimeout(function () {
          controller.abort()
        }, VIDEO_REQUEST_TIMEOUT_MS)
      }
      var headers = this.chatHeaders()
      if (this.isAdmin && this.currentChannelId) {
        headers['X-Channel-Id'] = String(this.currentChannelId)
      }
      var formData = new FormData()
      formData.append('model', this.currentModel)
      formData.append('prompt', prompt)
      formData.append('seconds', String(this.selectedVideoSeconds))
      formData.append('size', this.selectedVideoSize)
      formData.append('resolution_name', this.selectedVideoResolution)
      formData.append('preset', this.selectedVideoPreset)

      return fetch(this.chatMediaUrl('created/video'), {
        method: 'POST',
        headers: headers,
        body: formData,
        signal: controller ? controller.signal : undefined
      }).then(function (response) {
        if (timeoutId) clearTimeout(timeoutId)
        if (!response.ok) {
          return response.text().then(function (text) {
            var errMsg = '视频生成请求失败 (' + response.status + ')'
            try {
              var parsed = JSON.parse(text)
              errMsg = (parsed.error && parsed.error.message) || parsed.message || parsed.detail || errMsg
            } catch (e) {
              // Ignore non-JSON error bodies and surface the fallback message.
            }
            throw new Error(errMsg)
          })
        }
        return response.json()
      }).catch(function (err) {
        if (timeoutId) clearTimeout(timeoutId)
        if (err && err.name === 'AbortError') {
          throw new Error('视频生成超时，请稍后在任务接口查询')
        }
        throw err
      })
    },
    resolveVideoDisplayUrl: function (url) {
      if (!url) return Promise.resolve('')
      if (this.runtimeVideoMap[url]) return Promise.resolve(this.runtimeVideoMap[url])
      var self = this
      return this.fetchChatVideo(url)
        .then(function (response) {
          if (!response.ok) return ''
          return response.blob()
        })
        .then(function (blob) {
          if (!blob) return ''
          var objectUrl = URL.createObjectURL(blob)
          self.$set(self.runtimeVideoMap, url, objectUrl)
          return objectUrl
        })
        .catch(function () {
          return ''
        })
    },

    handleStop: function () {
      if (this.abortController) {
        this.abortController.abort()
        this.abortController = null
      }
      // Save whatever streaming text we have
      if (this.currentSession && this.streamingText) {
        var msgs = this.currentSession.messages
        var lastMsg = msgs[msgs.length - 1]
        if (lastMsg && lastMsg.role === 'assistant') {
          lastMsg.content = this.streamingText
        }
        this.currentSession.updatedAt = Date.now()
        saveSession(this.currentSession, this.storageNamespace)
        this.refreshSessions()
      }
      this.streaming = false
      this.videoGenerating = false
      this.streamingText = ''
    },
    mergeRuntimeImages: function (images) {
      var self = this
      Object.keys(images || {}).forEach(function (key) {
        if (images[key]) {
          self.$set(self.runtimeImageMap, key, images[key])
        }
      })
    },
    collectSessionVideoContentUrls: function (session) {
      var urls = []
      var messages = (session && session.messages) || []
      messages.forEach(function (message) {
        var videos = (message && message.videos) || []
        videos.forEach(function (video) {
          var url = video && (video.videoCacheKey || video.contentUrl)
          if (url && urls.indexOf(url) === -1) {
            urls.push(url)
          }
        })
      })
      return urls
    },
    hydrateSessionVideos: function (session) {
      if ((this.isAdmin && !this.apiKey) || !session) return Promise.resolve()
      var self = this
      var urls = this.collectSessionVideoContentUrls(session)
      if (!urls.length) return Promise.resolve()
      return Promise.all(urls.map(function (url) {
        return self.resolveVideoDisplayUrl(url)
      }))
    },
    revokeRuntimeVideos: function () {
      Object.keys(this.runtimeVideoMap || {}).forEach(function (key) {
        var objectUrl = this.runtimeVideoMap[key]
        if (objectUrl && String(objectUrl).indexOf('blob:') === 0) {
          URL.revokeObjectURL(objectUrl)
        }
      }.bind(this))
    },
    dropRuntimeImages: function (keys) {
      var self = this
      ;(keys || []).forEach(function (key) {
        if (key && Object.prototype.hasOwnProperty.call(self.runtimeImageMap, key)) {
          self.$delete(self.runtimeImageMap, key)
        }
      })
    },
    hydrateSessionImages: function (session) {
      var self = this
      var keys = collectSessionImageCacheKeys(session)
      if (keys.length === 0) return Promise.resolve()
      return getImageCaches(keys).then(function (images) {
        self.mergeRuntimeImages(images)
      })
    },
    ensureCachedImageSrc: function (cacheKey) {
      var self = this
      if (!cacheKey) return Promise.resolve('')
      if (this.runtimeImageMap[cacheKey]) {
        return Promise.resolve(this.runtimeImageMap[cacheKey])
      }
      return getImageCache(cacheKey).then(function (dataUrl) {
        if (dataUrl) {
          self.$set(self.runtimeImageMap, cacheKey, dataUrl)
        }
        return dataUrl || ''
      })
    },
    dataUrlToBlob: function (dataUrl) {
      if (!dataUrl) return null
      var parts = String(dataUrl).split(',')
      if (parts.length < 2) return null
      var mimeMatch = /^data:(.*?);base64$/i.exec(parts[0])
      var mimeType = mimeMatch && mimeMatch[1] ? mimeMatch[1] : 'image/png'
      var binary = atob(parts[1])
      var bytes = new Uint8Array(binary.length)
      for (var i = 0; i < binary.length; i++) {
        bytes[i] = binary.charCodeAt(i)
      }
      return new Blob([bytes], { type: mimeType })
    },
    buildDownloadFileName: function (name, dataUrl) {
      var baseName = String(name || 'chat-image').replace(/[\\/:*?"<>|]+/g, '-')
      var mimeMatch = /^data:(.*?);base64/i.exec(String(dataUrl || ''))
      var mimeType = mimeMatch && mimeMatch[1] ? mimeMatch[1] : 'image/png'
      var extMap = {
        'image/png': 'png',
        'image/jpeg': 'jpg',
        'image/jpg': 'jpg',
        'image/webp': 'webp',
        'image/gif': 'gif'
      }
      var extension = extMap[mimeType] || 'png'
      if (baseName.toLowerCase().endsWith('.' + extension)) {
        return baseName
      }
      return baseName + '.' + extension
    },
    getAspectRatioLabel: function (ratio) {
      return DEFAULT_ASPECT_RATIO_LABELS[ratio] || ratio
    },
    getVideoSizeLabel: function (size) {
      var normalized = String(size || '')
      var labelMap = {
        '720x1280': '竖屏 9:16 · 720x1280',
        '1024x1792': '竖屏 9:16 · 1024x1792',
        '1280x720': '横屏 16:9 · 1280x720',
        '1792x1024': '横屏 16:9 · 1792x1024',
        '1024x1024': '方形 1:1 · 1024x1024'
      }
      return labelMap[normalized] || normalized
    },
    buildImageFileFromDataUrl: function (dataUrl, name) {
      var blob = this.dataUrlToBlob(dataUrl)
      if (!blob) return null
      var fileName = this.buildDownloadFileName(name || 'chat-image', dataUrl)
      try {
        return new File([blob], fileName, { type: blob.type || 'image/png' })
      } catch (e) {
        blob.name = fileName
        return blob
      }
    },
    findModelMetaByName: function (modelName) {
      if (!modelName) return null
      if (modelName === this.currentModel) return this.currentModelMeta
      return this.resolveModelMeta(modelName, this.currentChannelId) || this.resolveModelMeta(modelName, null)
    },
    findFallbackEditableImageModel: function () {
      var currentChannelId = this.currentChannelId
      if (currentChannelId) {
        for (var i = 0; i < this.channelList.length; i++) {
          var channel = this.channelList[i]
          if (channel.channel_id !== currentChannelId) continue
          for (var j = 0; j < channel.models.length; j++) {
            var model = channel.models[j]
            if (model.model_type === 'image' && model.supports_image_edit) {
              return model
            }
          }
        }
      }
      for (var k = 0; k < this.modelList.length; k++) {
        var item = this.modelList[k]
        if (item.model_type === 'image' && item.supports_image_edit) {
          return item
        }
      }
      return null
    },
    focusChatInputSoon: function () {
      this.$nextTick(function () {
        if (this.$refs.chatInput && this.$refs.chatInput.focus) {
          this.$refs.chatInput.focus()
        }
      }.bind(this))
    },
    openImageDataUrl: function (dataUrl) {
      if (!dataUrl) return
      var blob = this.dataUrlToBlob(dataUrl)
      if (!blob) return
      var blobUrl = URL.createObjectURL(blob)
      var opened = window.open(blobUrl, '_blank', 'noopener,noreferrer')
      if (!opened) {
        var link = document.createElement('a')
        link.href = blobUrl
        link.target = '_blank'
        link.rel = 'noopener noreferrer'
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
      }
      setTimeout(function () {
        URL.revokeObjectURL(blobUrl)
      }, 60000)
    },
    handleOpenCachedImage: function (cacheKey) {
      var self = this
      this.ensureCachedImageSrc(cacheKey).then(function (src) {
        if (!src) {
          self.$message.warning('图片缓存不存在，请重新生成')
          return
        }
        self.openImageDataUrl(src)
      })
    },
    showImagePreview: function (src, cacheKey, name) {
      this.imagePreviewCacheKey = cacheKey || ''
      this.imagePreviewSrc = src || ''
      this.imagePreviewName = name || 'chat-image'
      this.imagePreviewVisible = !!src
    },
    handlePreviewCachedImage: function (payload) {
      var self = this
      var cacheKey = payload && payload.cacheKey
      var name = payload && payload.name
      this.ensureCachedImageSrc(cacheKey).then(function (src) {
        if (!src) {
          self.$message.warning('图片缓存不存在，请重新生成')
          return
        }
        self.showImagePreview(src, cacheKey, name || 'chat-image')
      })
    },
    closeImagePreview: function () {
      this.imagePreviewVisible = false
      this.imagePreviewCacheKey = ''
      this.imagePreviewSrc = ''
      this.imagePreviewName = ''
    },
    handleDownloadCachedImage: function (payload) {
      var self = this
      var cacheKey = payload && payload.cacheKey
      var name = payload && payload.name
      this.ensureCachedImageSrc(cacheKey).then(function (src) {
        if (!src) {
          self.$message.warning('图片缓存不存在，请重新生成')
          return
        }
        var blob = self.dataUrlToBlob(src)
        if (!blob) {
          self.$message.error('图片下载失败')
          return
        }
        var blobUrl = URL.createObjectURL(blob)
        var link = document.createElement('a')
        link.href = blobUrl
        link.download = self.buildDownloadFileName(name, src)
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
        setTimeout(function () {
          URL.revokeObjectURL(blobUrl)
        }, 60000)
      })
    },
    downloadPreviewImage: function () {
      if (!this.imagePreviewSrc) {
        this.$message.warning('图片缓存不存在，请重新生成')
        return
      }
      var blob = this.dataUrlToBlob(this.imagePreviewSrc)
      if (!blob) {
        this.$message.error('图片下载失败')
        return
      }
      var blobUrl = URL.createObjectURL(blob)
      var link = document.createElement('a')
      link.href = blobUrl
      link.download = this.buildDownloadFileName(this.imagePreviewName, this.imagePreviewSrc)
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      setTimeout(function () {
        URL.revokeObjectURL(blobUrl)
      }, 60000)
    },
    handleEditGeneratedImage: function (payload) {
      if (this.chatBusy) return
      var self = this
      var cacheKey = payload && payload.cacheKey
      var prompt = (payload && payload.prompt) || ''
      var targetModelName = (payload && payload.model) || this.currentModel
      var targetMeta = this.findModelMetaByName(targetModelName)
      if (!targetMeta || !targetMeta.supports_image_edit) {
        if (!this.isAdmin) return this.$message.warning('请先选择支持编辑的模型和分组')
        targetMeta = this.findFallbackEditableImageModel()
      }
      if (!targetMeta) {
        this.$message.warning('当前没有可用于图片编辑的模型')
        return
      }

      this.ensureCachedImageSrc(cacheKey).then(function (src) {
        if (!src) {
          self.$message.warning('图片缓存不存在，请重新生成')
          return
        }
        var file = self.buildImageFileFromDataUrl(src, (payload && payload.name) || 'generated-image')
        if (!file) {
          self.$message.error('无法加载待编辑图片')
          return
        }
        if (self.currentModel !== targetMeta.model_name) {
          self.handleModelChangeEvent(targetMeta.model_name)
        }
        self.imageActionMode = 'edit'
        self.editImageFile = file
        self.editImageName = file.name || ((payload && payload.name) || 'generated-image')
        self.editImagePreviewUrl = src
        self.inputText = prompt
        self.persistCurrentSessionImageOptions()
        self.focusChatInputSoon()
        self.$message.success('已将图片带入编辑模式')
      })
    },
    handleRegenerateImage: function (payload) {
      if (this.chatBusy) return
      var targetModelName = payload && payload.model
      if (targetModelName && targetModelName !== this.currentModel && this.findModelMetaByName(targetModelName)) {
        this.handleModelChangeEvent(targetModelName)
      }
      this.imageActionMode = 'generate'
      this.clearEditImage()
      this.inputText = (payload && payload.prompt) || ''
      this.persistCurrentSessionImageOptions()
      this.focusChatInputSoon()
      this.$message.success('已回填原提示词，可直接重新生成')
    },

    // ============ UI Helpers ============
    scrollToBottom: function () {
      var container = this.$refs.messagesContainer
      if (container) {
        container.scrollTop = container.scrollHeight
      }
    },

    checkMobile: function () {
      this.isMobile = window.innerWidth < 768
      if (this.isMobile) {
        this.sidebarCollapsed = true
      }
    },

    loadSiteConfig: function () {
      var self = this
      getSiteConfig().then(function (res) {
        var config = res.data || {}
        if (config.api_base_url) {
          self.apiBase = config.api_base_url.replace(/\/+$/, '').replace(/\/v1$/i, '')
        }
      }).catch(function () {
        self.apiBase = window.location.origin
      })
    },

    copyGuide: function (text) {
      if (!text) return
      if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(function () {}).catch(function () {})
      } else {
        var ta = document.createElement('textarea')
        ta.value = text
        document.body.appendChild(ta)
        ta.select()
        document.execCommand('copy')
        document.body.removeChild(ta)
      }
      this.$message.success('已复制到剪贴板')
    }
  }
}
</script>

<style lang="less" scoped>
.ai-chat {
  display: flex;
  height: 100%;
  position: relative;
  overflow: hidden;
  background: transparent;
  color: #1a1a2e;
}

// ============ Left Sidebar ============
.chat-sidebar {
  width: 280px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  background: rgba(255, 255, 255, 0.65);
  border-right: 1px solid rgba(255, 255, 255, 0.5);
  transition: background-color 0.3s cubic-bezier(0.4, 0, 0.2, 1), border-color 0.3s cubic-bezier(0.4, 0, 0.2, 1), color 0.3s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.3s cubic-bezier(0.4, 0, 0.2, 1), transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  z-index: 10;
  box-shadow: 4px 0 24px rgba(0, 0, 0, 0.02);

  &--collapsed {
    width: 0;
    overflow: hidden;
    border-right: none;
  }
}

// ============ Center Main ============
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  position: relative;
  z-index: 5;
}

/* Glass Topbar */
.chat-topbar {
  min-height: 60px;
  flex-wrap: wrap;
  row-gap: 6px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  background: rgba(255, 255, 255, 0.75);
  border-bottom: 1px solid rgba(255, 255, 255, 0.6);
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03);
}

.topbar-left {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 16px;
  min-width: 0;
}

.sidebar-toggle {
  font-size: 18px;
  color: #8c8c8c;
  cursor: pointer;
  padding: 8px;
  border-radius: 8px;
  transition: background-color 0.2s, border-color 0.2s, color 0.2s, box-shadow 0.2s, transform 0.2s;
  background: rgba(0, 0, 0, 0.03);

  &:hover {
    color: #667eea;
    background: rgba(102, 126, 234, 0.08);
  }
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.apikey-tag {
  border-radius: 6px;
  font-weight: 600;
  font-size: 12px;
  padding: 2px 10px;
}

.image-toolbar {
  max-width: 800px;
  margin: 0 auto 12px;
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  padding: 12px 14px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.72);
  border: 1px solid rgba(255, 255, 255, 0.88);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.04);
}

.image-toolbar-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.image-toolbar-item--mode {
  margin-right: 8px;
}

.image-toolbar-label {
  font-size: 12px;
  color: #8c8c8c;
  font-weight: 600;
}

.image-toolbar-note {
  margin-left: auto;
  font-size: 12px;
  color: #667085;
  font-weight: 600;
}

.image-edit-panel {
  max-width: 800px;
  margin: 0 auto 12px;
  padding: 14px 16px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.72);
  border: 1px solid rgba(255, 255, 255, 0.88);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.04);
}

.image-edit-input {
  display: none;
}

.image-edit-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.image-edit-help {
  font-size: 12px;
  color: #8c8c8c;
}

.image-edit-preview-card {
  margin-top: 12px;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 12px;
  border-radius: 16px;
  background: rgba(246, 248, 252, 0.92);
  border: 1px solid rgba(102, 126, 234, 0.12);
}

.image-edit-preview-image {
  width: 88px;
  height: 88px;
  object-fit: cover;
  border-radius: 14px;
  flex-shrink: 0;
  cursor: zoom-in;
}

.image-edit-preview-meta {
  min-width: 0;
}

.image-edit-preview-title {
  font-size: 14px;
  font-weight: 700;
  color: #1a1a2e;
  word-break: break-word;
}

.image-edit-preview-desc {
  margin-top: 4px;
  font-size: 12px;
  color: #8c8c8c;
}

// ============ Messages Area ============
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px 0;
  display: flex;
  flex-direction: column;
  scroll-behavior: smooth;

  /* Transparent scrollbar */
  &::-webkit-scrollbar { width: 5px; }
  &::-webkit-scrollbar-track { background: transparent; }
  &::-webkit-scrollbar-thumb { background: rgba(0, 0, 0, 0.1); border-radius: 10px; }
}

.welcome-screen {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  text-align: center;
  color: #1a1a2e;
  animation: fadeIn 0.8s ease;
}

.welcome-icon {
  width: 80px; height: 80px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1), rgba(118, 75, 162, 0.1));
  border-radius: 24px;
  display: flex; align-items: center; justify-content: center;
  font-size: 40px; color: #667eea;
  margin-bottom: 24px;
  border: 1px solid rgba(102, 126, 234, 0.2);
  box-shadow: 0 10px 30px rgba(102, 126, 234, 0.1);
}

.welcome-title { font-size: 28px; font-weight: 800; margin-bottom: 12px; }
.welcome-desc { font-size: 15px; color: #8c8c8c; max-width: 400px; line-height: 1.6; }

.error-bubble {
  margin: 16px auto;
  padding: 10px 20px;
  background: rgba(255, 77, 79, 0.1);
  border: 1px solid rgba(255, 77, 79, 0.2);
  border-radius: 12px;
  color: #ff4d4f;
  font-size: 13px;
  display: flex; align-items: center; gap: 8px;
}

// ============ Input Area ============
.chat-input-area {
  padding: 16px 24px 24px;
  background: rgba(255, 255, 255, 0.5);
  border-top: 1px solid rgba(255, 255, 255, 0.7);
  flex-shrink: 0;
  position: relative;
  z-index: 10;
}

.input-wrapper {
  max-width: 800px;
  margin: 0 auto;
  display: flex;
  align-items: flex-end;
  gap: 12px;
  background: rgba(255, 255, 255, 0.85);
  border-radius: 18px;
  padding: 10px 10px 10px 20px;
  border: 1px solid rgba(255, 255, 255, 0.9);
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.05);
  transition: background-color 0.3s cubic-bezier(0.4, 0, 0.2, 1), border-color 0.3s cubic-bezier(0.4, 0, 0.2, 1), color 0.3s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.3s cubic-bezier(0.4, 0, 0.2, 1), transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);

  &:focus-within {
    border-color: #667eea;
    background: #fff;
    box-shadow: 0 15px 50px rgba(102, 126, 234, 0.12);
  }
}

.chat-textarea {
  flex: 1;
  border: none !important;
  background: transparent !important;
  box-shadow: none !important;
  resize: none;
  padding: 8px 0;
  font-size: 15px;
  line-height: 1.6;
  color: #1a1a2e;

  &::placeholder { color: #bfbfbf; }
  &:focus { border: none !important; box-shadow: none !important; }
}

.input-actions { display: flex; align-items: center; flex-shrink: 0; }

.send-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
  border: none !important;
  width: 40px; height: 40px;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
  transition: background-color 0.2s, border-color 0.2s, color 0.2s, box-shadow 0.2s, transform 0.2s;

  &:hover:not([disabled]) { transform: scale(1.02); box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4); }
  &:disabled { background: #e0e4eb !important; color: #a4abb8 !important; box-shadow: none !important; cursor: not-allowed; }
  .anticon { font-size: 18px; }
}

.stop-btn {
  width: 40px; height: 40px;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 4px 12px rgba(255, 77, 79, 0.3);
}

.input-hint {
  font-size: 11px;
  color: #bfbfbf;
  text-align: center;
  margin-top: 10px;
  font-weight: 500;
}

.image-preview-modal-body {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.image-preview-modal-image {
  display: block;
  width: 100%;
  max-height: 72vh;
  object-fit: contain;
  border-radius: 16px;
  background: #f6f8fb;
}

.image-preview-modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

// ============ Responsive ============
@media (max-width: 768px) {
  .chat-sidebar {
    position: fixed; left: 0; top: 0; bottom: 0; z-index: 20;
    &--collapsed { transform: translateX(-100%); width: 260px; }
  }
  .chat-messages { padding: 12px 10px; }
  .chat-input-area { padding: 10px 15px 15px; }
  .image-toolbar {
    align-items: flex-start;
  }
  .image-toolbar-note {
    margin-left: 0;
    width: 100%;
  }
  .image-edit-preview-card {
    align-items: flex-start;
    flex-direction: column;
  }
  .image-preview-modal-image {
    max-height: 56vh;
  }
  .guide-panel {
    position: fixed; right: 0; top: 0; bottom: 0; z-index: 25;
    width: 320px; transform: translateX(100%);
    &--open { transform: translateX(0); }
  }
}

// ============ Guide Panel ============
.guide-panel {
  width: 0;
  flex-shrink: 0;
  overflow: hidden;
  transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border-left: 1px solid rgba(0, 0, 0, 0.06);
  background: #fafbff;
  display: flex;
  flex-direction: column;

  &--open {
    width: 360px;
  }
}

.guide-panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.06);
  flex-shrink: 0;
  background: #fff;
}

.guide-panel-title {
  font-size: 14px;
  font-weight: 600;
  color: #1a1a2e;

  .anticon {
    margin-right: 6px;
    color: #667eea;
  }
}

.guide-close-btn {
  font-size: 14px;
  color: #8c8c8c;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  transition: background-color 0.2s, border-color 0.2s, color 0.2s, box-shadow 0.2s, transform 0.2s;

  &:hover {
    color: #667eea;
    background: rgba(102, 126, 234, 0.06);
  }
}

.guide-panel-body {
  flex: 1;
  overflow-y: auto;
  padding: 16px;

  &::-webkit-scrollbar {
    width: 4px;
  }
  &::-webkit-scrollbar-track {
    background: transparent;
  }
  &::-webkit-scrollbar-thumb {
    background: rgba(0, 0, 0, 0.1);
    border-radius: 2px;
  }
}

.guide-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 16px;
  color: #bbb;
  text-align: center;

  p {
    margin-top: 12px;
    font-size: 13px;
  }
}

.guide-section {
  margin-bottom: 20px;
}

.guide-section-title {
  font-size: 12px;
  font-weight: 600;
  color: #8c8c8c;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 10px;
  padding-bottom: 6px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.06);
}

.guide-info-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  flex-wrap: wrap;
}

.guide-info-label {
  font-size: 12px;
  color: #8c8c8c;
  min-width: 90px;
  flex-shrink: 0;
}

.guide-code-row {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
  flex: 1;
}

.guide-code {
  font-size: 12px;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
  background: rgba(102, 126, 234, 0.06);
  color: #667eea;
  padding: 2px 6px;
  border-radius: 4px;
  word-break: break-all;

  &--muted {
    background: #f5f5f5;
    color: #595959;
  }
}

.guide-copy-icon {
  font-size: 13px;
  color: #bbb;
  cursor: pointer;
  flex-shrink: 0;
  transition: color 0.2s;

  &:hover {
    color: #667eea;
  }
}

.guide-codeblock-wrap {
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid rgba(0, 0, 0, 0.08);
}

.guide-codeblock-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 12px;
  background: #2d2d2d;
  font-size: 11px;
  color: #aaa;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;

  .guide-copy-icon {
    color: #888;
    &:hover {
      color: #ddd;
    }
  }
}

.guide-codeblock {
  margin: 0;
  padding: 12px;
  background: #1e1e1e;
  color: #d4d4d4;
  font-size: 12px;
  font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
  line-height: 1.6;
  overflow-x: auto;
  white-space: pre;
  max-height: 300px;
  overflow-y: auto;

  &::-webkit-scrollbar {
    width: 4px;
    height: 4px;
  }
  &::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.15);
    border-radius: 2px;
  }
}

.guide-toggle-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  border-radius: 6px;
  font-size: 13px;
}


/deep/ .guide-tabs {
  .ant-tabs-nav {
    margin-bottom: 8px;
  }
  .ant-tabs-tab {
    padding: 4px 8px;
    font-size: 12px;
  }
}
</style>

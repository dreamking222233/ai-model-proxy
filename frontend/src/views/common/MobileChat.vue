<template>
  <div class="mobile-chat">
    <!-- Header -->
    <header class="chat-header">
      <div class="header-left">
        <a-button type="link" class="menu-btn" @click="sessionDrawerVisible = true">
          <a-icon type="menu-unfold" />
        </a-button>
        <div class="model-info-container" @click="modelSelectorVisible = true">
          <div class="model-info">
            <div class="model-name">{{ selectedModelLabel }}</div>
            <div class="model-status">
              <span class="status-dot" :class="{ 'status-dot--active': !routeHint }"></span>
              {{ routeHint || '已就绪' }}
            </div>
          </div>
          <a-button size="small" type="primary" ghost class="switch-model-btn">
            切换
          </a-button>
        </div>
      </div>
      <div class="header-right">
        <a-button type="link" class="home-btn" @click="$router.push('/user/dashboard')">
          <a-icon type="home" />
        </a-button>
        <div v-if="isImageModel || isVideoModel" class="balance-tag">
          <a-icon :type="isVideoModel ? 'video-camera' : 'picture'" /> {{ formatCredit(imageCreditBalance) }}
        </div>
        <a-button type="link" class="new-chat-btn" @click="handleNewSession">
          <a-icon type="plus-circle" />
        </a-button>
      </div>
    </header>
    <ChatGroupSelector v-bind="groupSelectorProps" @change="selectGroup" @refresh="loadChatCatalog" />

    <!-- Session Drawer -->
    <a-drawer
      title="对话记录"
      placement="left"
      :visible="sessionDrawerVisible"
      @close="sessionDrawerVisible = false"
      width="80%"
      wrapClassName="mobile-session-drawer"
    >
      <SessionList
        :sessions="sessions"
        :currentId="currentSessionId"
        @new-session="handleNewSessionWithClose"
        @select="handleSelectSessionWithClose"
        @delete="handleDeleteSession"
        @clear-all="handleClearAll"
      />
      <div class="drawer-footer">
        <a-button block icon="home" @click="$router.push('/user/dashboard')">返回工作台</a-button>
      </div>
    </a-drawer>

    <!-- Model Selector Modal (Mobile optimized) -->
    <a-modal
      v-model="modelSelectorVisible"
      title="选择模型"
      :footer="null"
      centered
      wrapClassName="mobile-model-modal"
      width="90%"
    >
      <ModelSelector
        :isAdmin="isAdmin"
        :disabled="chatBusy"
        :models="modelList"
        :channels="channelList"
        :value="currentModel"
        :channelId.sync="currentChannelId"
        @change="handleModelChangeWithClose"
        @channel-change="handleChannelChangeEvent"
      />
    </a-modal>

    <!-- Chat Messages -->
    <div class="chat-content" ref="messagesContainer">
      <div v-if="!currentMessages.length" class="welcome-screen">
        <div class="welcome-icon">
          <a-icon :type="isVideoModel ? 'video-camera' : (isImageModel ? 'picture' : 'robot')" />
        </div>
        <h2 class="welcome-title">{{ isVideoModel ? 'AI 视频' : (isImageModel ? 'AI 生图' : 'AI 对话') }}</h2>
        <p class="welcome-desc">
          {{ routeHint || imageWelcomeText }}
        </p>
      </div>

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

      <div v-if="errorMsg" class="error-bubble">
        <a-icon type="exclamation-circle" />
        <span>{{ errorMsg }}</span>
      </div>
      
      <!-- Bottom spacing for input -->
      <div class="bottom-spacer"></div>
    </div>

    <!-- Input Area -->
    <div class="chat-input-container" :class="{ 'has-toolbar': isImageModel || isVideoModel }">
      <!-- Image Toolbar -->
      <div v-if="isImageModel" class="image-mobile-toolbar">
        <div class="toolbar-scroll">
          <div class="toolbar-item">
            <span class="label">尺寸</span>
            <a-select v-model="selectedImageSize" size="small" style="width: 80px" :dropdownMatchSelectWidth="false">
              <a-select-option v-for="size in currentImageSizeOptions" :key="size" :value="size">
                {{ size }}
              </a-select-option>
            </a-select>
          </div>
          <div class="toolbar-item">
            <span class="label">比例</span>
            <a-select v-model="selectedAspectRatio" size="small" style="width: 90px" :dropdownMatchSelectWidth="false">
              <a-select-option v-for="ratio in aspectRatioOptions" :key="ratio" :value="ratio">
                {{ getAspectRatioLabel(ratio) }}
              </a-select-option>
            </a-select>
          </div>
          <div v-if="supportsImageEdit" class="toolbar-item">
            <a-switch 
              size="small" 
              :checked="imageActionMode === 'edit'" 
              @change="val => imageActionMode = val ? 'edit' : 'generate'" 
            />
            <span class="label ml-2">编辑模式</span>
          </div>
          <!-- Extra spacer for scroll right padding -->
          <div class="toolbar-spacer"></div>
        </div>
      </div>

      <!-- Video Toolbar -->
      <div v-if="isVideoModel" class="image-mobile-toolbar">
        <div class="toolbar-scroll">
          <div class="toolbar-item">
            <span class="label">模式</span>
            <a-select v-model="videoActionMode" size="small" style="width: 86px" :dropdownMatchSelectWidth="false">
              <a-select-option value="text" :disabled="videoCapabilities.supports_text_to_video === false">文生</a-select-option>
              <a-select-option value="image" :disabled="videoCapabilities.supports_image_to_video === false">图生</a-select-option>
            </a-select>
          </div>
          <div class="toolbar-item">
            <span class="label">时长</span>
            <a-select v-model="selectedVideoSeconds" size="small" style="width: 76px" :dropdownMatchSelectWidth="false">
              <a-select-option v-for="seconds in videoSecondsOptions" :key="seconds" :value="seconds">
                {{ seconds }}秒
              </a-select-option>
            </a-select>
          </div>
          <div class="toolbar-item">
            <span class="label">画面</span>
            <a-select v-model="selectedVideoSize" size="small" style="width: 132px" :dropdownMatchSelectWidth="false">
              <a-select-option v-for="size in videoSizeOptions" :key="size" :value="size">
                {{ size }}
              </a-select-option>
            </a-select>
          </div>
          <div class="toolbar-spacer"></div>
        </div>
      </div>

      <div v-if="isVideoImageMode && videoReferencePreviewUrl" class="mobile-edit-preview">
        <div class="preview-card">
          <img :src="videoReferencePreviewUrl" alt="video-reference" />
          <div class="preview-close" @click="clearVideoReference">
            <a-icon type="close-circle" />
          </div>
        </div>
      </div>

      <!-- Image Edit Preview -->
      <div v-if="isImageEditMode && editImagePreviewUrl" class="mobile-edit-preview">
        <div class="preview-card">
          <img :src="editImagePreviewUrl" alt="source" />
          <div class="preview-close" @click="clearEditImage">
            <a-icon type="close-circle" />
          </div>
        </div>
      </div>

      <!-- Text Input -->
      <div class="input-wrapper">
        <a-button v-if="isImageEditMode" shape="circle" icon="upload" class="upload-btn" @click="triggerEditImagePick" />
        <a-button v-if="isVideoImageMode" shape="circle" icon="upload" class="upload-btn" @click="triggerVideoReferencePick" />
        <a-textarea
          ref="chatInput"
          v-model="inputText"
          :placeholder="inputPlaceholder"
          :autoSize="{ minRows: 1, maxRows: 4 }"
          @keydown="handleKeydown"
          :disabled="!!routeHint || imageGenerating || videoGenerating"
          class="mobile-textarea"
        />
        <div class="input-actions">
          <a-button
            v-if="!streaming"
            type="primary"
            shape="circle"
            :disabled="!canSend"
            :loading="imageGenerating || videoGenerating"
            @click="handleSend"
            class="mobile-send-btn"
          >
            <a-icon type="arrow-up" />
          </a-button>
          <a-button
            v-else
            type="danger"
            shape="circle"
            @click="handleStop"
            class="mobile-stop-btn"
          >
            <a-icon type="pause" />
          </a-button>
        </div>
      </div>
    </div>

    <!-- Hidden Input for Image Upload -->
    <input
      ref="editImageInput"
      type="file"
      accept="image/*"
      style="display: none"
      @change="handleEditImageSelected"
    >
    <input
      ref="videoReferenceInput"
      type="file"
      accept="image/*"
      style="display: none"
      @change="handleVideoReferenceSelected"
    >

    <!-- Image Preview Modal -->
    <a-modal
      :visible="imagePreviewVisible"
      :footer="null"
      centered
      width="100%"
      wrapClassName="mobile-fullscreen-preview"
      @cancel="closeImagePreview"
    >
      <div class="fullscreen-preview-body" @click="closeImagePreview">
        <img v-if="imagePreviewSrc" :src="imagePreviewSrc" class="preview-img">
        <div class="preview-overlay-actions" @click.stop>
          <a-button shape="round" icon="download" @click="downloadPreviewImage">保存图片</a-button>
          <a-button shape="round" icon="close" @click="closeImagePreview">关闭</a-button>
        </div>
      </div>
    </a-modal>

    <!-- Scroll to bottom -->
    <div v-if="showScrollBottom" class="scroll-bottom-btn" @click="scrollToBottom">
      <a-icon type="arrow-down" />
    </div>
  </div>
</template>

<script>
import 'highlight.js/styles/github-dark.css'
import ChatMessage from '@/components/chat/ChatMessage.vue'
import SessionList from '@/components/chat/SessionList.vue'
import chatGroupMixin from '@/components/chat/chatGroupMixin'
import ModelSelector from '@/components/chat/ModelSelector.vue'
import { getBalance } from '@/api/user'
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
  collectSessionImageCacheKeys
} from '@/utils/chatStorage'

var DEFAULT_IMAGE_SIZES = ['512', '1K', '2K', '4K']
var DEFAULT_ASPECT_RATIOS = ['1:1', '16:9', '9:16', '4:3', '3:4']
var IMAGE_REQUEST_TIMEOUT_MS = 10 * 60 * 1000
var VIDEO_REQUEST_TIMEOUT_MS = 20 * 60 * 1000
var VIDEO_SECONDS_OPTIONS = [6, 10, 12, 16, 20]
var VIDEO_SIZE_OPTIONS = ['720x1280', '1280x720', '1024x1024', '1024x1792', '1792x1024']

export default {
  mixins: [chatGroupMixin],
  name: 'MobileChat',
  components: {
    ChatMessage,
    SessionList,
    ModelSelector
  },
  data: function () {
    return {
      sessionDrawerVisible: false,
      modelSelectorVisible: false,
      showScrollBottom: false,
      // Sessions
      sessions: [],
      currentSessionId: '',
      // Models
      modelList: [],
      channelList: [],
      currentModel: '',
      currentChannelId: null,
      // API Key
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
      // Video generation
      videoGenerating: false,
      videoActionMode: 'text',
      selectedVideoSeconds: 10,
      selectedVideoSize: '1280x720',
      selectedVideoResolution: '720p',
      selectedVideoPreset: 'normal',
      videoReferenceFile: null,
      videoReferencePreviewUrl: '',
      videoReferenceName: '',
      imagePreviewVisible: false,
      imagePreviewSrc: '',
      imagePreviewName: '',
      // Streaming
      streaming: false,
      streamingText: '',
      abortController: null,
      // Error
      errorMsg: ''
    }
  },
  computed: {
    isAdmin: function () {
      return this.$route.meta && this.$route.meta.isAdmin === true
    },
    storageNamespace: function () {
      return this.isAdmin ? 'admin_ai_chat' : 'user_ai_chat'
    },
    currentSession: function () {
      var id = this.currentSessionId
      return this.sessions.find(function (s) { return s.id === id }) || null
    },
    currentMessages: function () {
      var msgs = this.currentSession ? this.currentSession.messages : []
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
    selectedModelLabel: function () {
      if (!this.currentModel) return '选择模型'
      var meta = this.currentModelMeta
      return meta ? (meta.display_name || meta.model_name) : this.currentModel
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
        return rules.map(item => item.resolution_code)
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
      var normalized = capabilities.map(function (item) { return Number(item) }).filter(function (item) { return item > 0 })
      return normalized.length > 0 ? normalized : VIDEO_SECONDS_OPTIONS
    },
    videoSizeOptions: function () {
      var capabilities = Array.isArray(this.currentModelMeta && this.currentModelMeta.video_size_capabilities)
        ? this.currentModelMeta.video_size_capabilities
        : []
      return capabilities.length > 0 ? capabilities : VIDEO_SIZE_OPTIONS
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
        var fallbackRule = rules.find(item => Number(item.is_default) === 1) || rules[0]
        return Number(fallbackRule.credit_cost || 0)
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
      if (['request', 'free'].includes(meta.billing_type)) return 0
      return Number(meta.image_credit_multiplier || 0.5) * Number(this.selectedVideoSeconds || 6)
    },
    hasEnoughVideoCredits: function () {
      if (!this.isVideoModel) return true
      return Number(this.imageCreditBalance || 0) >= Number(this.currentVideoCreditCost || 0)
    },
    imageWelcomeText: function () {
      if (this.isVideoModel) {
        return this.isVideoImageMode ? '上传参考图并输入提示词生成视频' : '输入提示词生成视频'
      }
      if (!this.isImageModel) return '选择模型，开始与 AI 对话'
      if (this.isImageEditMode) return '上传原图并输入要求进行编辑'
      return '选择生图模型，输入提示词生成图片'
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
    inputPlaceholder: function () {
      if (this.routeHint) return this.routeHint
      if (!this.currentModel) return '请先选择模型...'
      if (this.isImageModel && !this.hasEnoughImageCredits) return '图片积分不足...'
      if (this.isVideoModel && !this.hasEnoughVideoCredits) return '媒体积分不足...'
      if (this.isImageEditMode && !this.editImageFile) return '上传待编辑图片...'
      if (this.isVideoImageMode && !this.videoReferenceFile) return '上传视频参考图...'
      if (this.isVideoModel) return '描述你想生成的视频...'
      return '输入消息...'
    },
    relayBase: function () {
      return window.location.origin.replace(/\/+$/, '').replace(/\/v1$/i, '')
    },
    currentModelApiType: function () {
      return (this.currentModelMeta && this.currentModelMeta.api_type) || 'openai'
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
    }
  },
  created: function () {
    this.loadSessions()
    this.loadChatCatalog()
    this.loadBalance()
  },
  mounted: function () {
    this.$refs.messagesContainer.addEventListener('scroll', this.handleScroll)
  },
  beforeDestroy: function () {
    if (this.abortController) this.abortController.abort()
    this.revokeRuntimeVideos()
    if (this.$refs.messagesContainer) {
      this.$refs.messagesContainer.removeEventListener('scroll', this.handleScroll)
    }
  },
  methods: {
    formatCredit: function (value) {
      var num = Number(value || 0)
      if (Math.abs(num - Math.round(num)) < 0.0001) return String(Math.round(num))
      return num.toFixed(2).replace(/\.?0+$/, '')
    },
    getAspectRatioLabel: function (ratio) {
      var labels = {
        '1:1': '1:1 方',
        '16:9': '16:9 横',
        '9:16': '9:16 竖',
        '4:3': '4:3 横',
        '3:4': '3:4 竖'
      }
      return labels[ratio] || ratio
    },
    handleScroll: function () {
      var el = this.$refs.messagesContainer
      if (!el) return
      this.showScrollBottom = el.scrollHeight - el.scrollTop - el.clientHeight > 300
    },
    scrollToBottom: function () {
      this.$nextTick(() => {
        var el = this.$refs.messagesContainer
        if (el) {
          el.scrollTo({ top: el.scrollHeight, behavior: 'smooth' })
        }
      })
    },
    // ============ Logic adapted from AiChat.vue ============
    getStorageSessions: function () {
      return getSessions(this.storageNamespace)
    },
    refreshSessions: function () {
      this.sessions = this.getStorageSessions()
    },
    resolveModelMeta: function (modelName, channelId) {
      if (!modelName) return null
      if (channelId) {
        var ch = this.channelList.find(c => c.channel_id === channelId)
        if (ch) {
          var m = ch.models.find(mod => mod.model_name === modelName)
          if (m) return m
        }
      }
      return this.modelList.find(m => m.model_name === modelName) || null
    },
    getEnabledImageResolutionRules: function (meta) {
      var rules = Array.isArray(meta && meta.image_resolution_rules) ? meta.image_resolution_rules : []
      return rules.filter(item => Number(item.enabled) === 1).sort((a, b) => Number(a.sort_order || 0) - Number(b.sort_order || 0))
    },
    getDefaultImageSize: function (meta) {
      var rules = this.getEnabledImageResolutionRules(meta)
      if (rules.length > 0) {
        var def = rules.find(item => Number(item.is_default) === 1) || rules[0]
        return def.resolution_code
      }
      return '1K'
    },
    ensureImageOptionsForCurrentModel: function () {
      if (!this.isImageModel) {
        this.imageActionMode = 'generate'
        return
      }
      var sessionOptions = (this.currentSession && this.currentSession.imageOptions) || {}
      const size = sessionOptions.size || this.getDefaultImageSize(this.currentModelMeta)
      this.selectedImageSize = this.currentImageSizeOptions.includes(size) ? size : this.currentImageSizeOptions[0]
      this.selectedAspectRatio = sessionOptions.aspectRatio || '1:1'
      this.imageActionMode = (this.supportsImageEdit && sessionOptions.mode === 'edit') ? 'edit' : 'generate'
    },
    ensureVideoOptionsForCurrentModel: function () {
      if (!this.isVideoModel) {
        this.videoActionMode = 'text'
        return
      }
      var sessionOptions = (this.currentSession && this.currentSession.videoOptions) || {}
      this.videoActionMode = this.videoCapabilities.supports_text_to_video === false ||
        (sessionOptions.mode === 'image' && this.videoCapabilities.supports_image_to_video !== false) ? 'image' : 'text'
      var secondsOptions = this.videoSecondsOptions
      this.selectedVideoSeconds = Number(sessionOptions.seconds || this.selectedVideoSeconds || 10)
      if (secondsOptions.indexOf(this.selectedVideoSeconds) === -1) {
        this.selectedVideoSeconds = secondsOptions.indexOf(15) !== -1 ? 15 : (secondsOptions[0] || 10)
      }
      var sizeOptions = this.videoSizeOptions
      this.selectedVideoSize = sessionOptions.size || this.selectedVideoSize || '1280x720'
      if (sizeOptions.indexOf(this.selectedVideoSize) === -1) {
        this.selectedVideoSize = sizeOptions.indexOf('1280x720') !== -1 ? '1280x720' : (sizeOptions[0] || '1280x720')
      }
      this.persistCurrentSessionVideoOptions()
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
    loadSessions: function () {
      this.sessions = this.getStorageSessions()
      if (this.sessions.length > 0) {
        this.currentSessionId = this.sessions[0].id
        this.currentModel = this.sessions[0].model || ''
        this.currentGroupId = this.sessions[0].groupId || null
        this.currentChannelId = this.sessions[0].channelId || null
        if (this.sessions[0].videoOptions) {
          this.videoActionMode = this.sessions[0].videoOptions.mode || this.videoActionMode
          this.selectedVideoSeconds = Number(this.sessions[0].videoOptions.seconds || this.selectedVideoSeconds)
          this.selectedVideoSize = this.sessions[0].videoOptions.size || this.selectedVideoSize
        }
        this.hydrateSessionImages(this.sessions[0])
        this.hydrateSessionVideos(this.sessions[0])
      }
    },
    loadBalance: function () {
      getBalance().then(res => {
        this.imageCreditBalance = Number((res.data || {}).image_credit_balance || 0)
      })
    },
    handleNewSession: function () {
      if (this.chatBusy) return
      var session = createSession({
        model: this.currentModel,
        groupId: this.currentGroupId,
        channelId: this.currentChannelId,
        videoOptions: {
          mode: this.videoActionMode,
          seconds: this.selectedVideoSeconds,
          size: this.selectedVideoSize
        }
      }, this.storageNamespace)
      this.refreshSessions()
      this.currentSessionId = session.id
      this.runtimeImageMap = {}
      this.runtimeVideoMap = {}
      this.errorMsg = ''
    },
    handleNewSessionWithClose: function () {
      this.handleNewSession()
      this.sessionDrawerVisible = false
    },
    handleSelectSessionWithClose: function (id) {
      if (this.chatBusy) return
      this.errorMsg = ''
      this.clearEditImage()
      this.clearVideoReference()
      this.currentSessionId = id
      this.sessionDrawerVisible = false
      var session = this.sessions.find(s => s.id === id)
      if (session) {
        this.currentModel = session.model || this.currentModel
        this.currentChannelId = session.channelId || null
        this.restoreChatGroup(session.groupId)
        this.ensureVideoOptionsForCurrentModel()
        this.hydrateSessionImages(session)
        this.hydrateSessionVideos(session)
      }
    },
    handleModelChangeWithClose: function (model) {
      if (this.chatBusy) return
      const previousGroup = this.currentModel === model ? this.currentGroupId : null
      this.currentModel = model
      this.errorMsg = ''
      this.restoreChatGroup(previousGroup)
      this.modelSelectorVisible = false
      this.ensureVideoOptionsForCurrentModel()
      if (this.currentSession) {
        this.currentSession.model = model
        this.currentSession.groupId = this.currentGroupId
        saveSession(this.currentSession, this.storageNamespace)
        this.refreshSessions()
      }
    },
    handleChannelChangeEvent: function (id) {
      this.currentChannelId = id
    },
    handleDeleteSession: function (id) {
      if (this.chatBusy) return
      deleteSession(id, this.storageNamespace)
      this.refreshSessions()
      if (this.currentSessionId === id) {
        this.currentSessionId = this.sessions.length > 0 ? this.sessions[0].id : ''
        if (this.currentSessionId) this.handleSelectSessionWithClose(this.currentSessionId)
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
    handleKeydown: function (e) {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault()
        if (this.canSend) this.handleSend()
      }
    },
    handleStop: function () {
      if (this.abortController) this.abortController.abort()
      this.streaming = false
      this.videoGenerating = false
    },
    handleSend: function () {
      if (!this.canSend) return
      this.rememberChatRoute()
      if (this.isImageModel) {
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

      var session = this.ensureCurrentSession()
      session.messages.push({ role: 'user', content: text, timestamp: Date.now() })
      if (session.messages.length === 1) autoTitle(session)
      
      var assistantMsg = { role: 'assistant', content: '', timestamp: Date.now() }
      session.messages.push(assistantMsg)
      saveSession(session, this.storageNamespace)
      this.refreshSessions()

      this.streaming = true
      this.streamingText = ''
      var apiMessages = session.messages.filter(m => m.content).map(m => ({ role: m.role, content: m.content }))

      this.abortController = streamChat({
        siteHeaders: this.chatHeaders(),
        groupId: this.currentGroupId,
        model: this.currentModel,
        apiType: this.currentModelApiType,
        messages: apiMessages,
        onMessage: delta => { this.streamingText += delta },
        onDone: full => {
          assistantMsg.content = full
          this.streaming = false
          this.streamingText = ''
          saveSession(session, this.storageNamespace)
          this.refreshSessions()
        },
        onError: err => {
          if (this.streamingText) assistantMsg.content = this.streamingText
          else session.messages.pop()
          this.streamingText = ''
          this.streaming = false
          saveSession(session, this.storageNamespace)
          this.refreshSessions()
          this.errorMsg = err.message || '请求失败'
        }
      })
    },
    ensureCurrentSession: function () {
      if (this.currentSession) return this.currentSession
      var session = createSession({ model: this.currentModel, groupId: this.currentGroupId, channelId: this.currentChannelId }, this.storageNamespace)
      this.refreshSessions()
      this.currentSessionId = session.id
      return session
    },
    // Image Generation Logic (simplified for MobileChat.vue)
    handleGenerateImage: function () {
      if (!this.canSend || !this.isImageModel) return
      var prompt = this.inputText.trim()
      var session = this.ensureCurrentSession()
      this.errorMsg = ''
      this.inputText = ''
      this.imageGenerating = true
      
      session.messages.push({ role: 'user', content: prompt, timestamp: Date.now(), requestKind: this.isImageEditMode ? 'image_edit' : 'image_generation' })
      var lastMsg = { role: 'assistant', kind: 'image_generating', content: '正在生成图片，可能需要数分钟...', timestamp: Date.now(), images: [], meta: { aspectRatio: this.selectedAspectRatio } }
      session.messages.push(lastMsg)
      saveSession(session, this.storageNamespace)
      this.refreshSessions()

      this.sendImageRequest(prompt).then(res => {
        return this.buildImageResultItems(session, res.data || []).then(images => {
          lastMsg.kind = 'image_result'
          this.$set(lastMsg, 'images', images)
          lastMsg.meta = { model: this.currentModel, prompt, aspectRatio: this.selectedAspectRatio }
          this.imageGenerating = false
          saveSession(session, this.storageNamespace)
          this.refreshSessions()
          this.loadBalance()
        })
      }).catch(err => {
        session.messages.pop()
        this.imageGenerating = false
        this.errorMsg = err.message || '生图失败，请稍后重试'
        session.updatedAt = Date.now()
        saveSession(session, this.storageNamespace)
        this.refreshSessions()
        this.loadBalance()
      })
    },
    sendImageRequest: function (prompt) {
      var controller = typeof AbortController !== 'undefined' ? new AbortController() : null
      var timeoutId = null
      if (controller) {
        timeoutId = setTimeout(function () {
          controller.abort()
        }, IMAGE_REQUEST_TIMEOUT_MS)
      }

      const headers = this.chatHeaders()
      const payload = { model: this.currentModel, prompt, response_format: 'b64_json', image_size: this.selectedImageSize, aspect_ratio: this.selectedAspectRatio, n: 1 }
      let body
      if (this.isImageEditMode) {
        body = new FormData()
        Object.entries(payload).forEach(([key, value]) => body.append(key, value))
        body.append('image', this.editImageFile, this.editImageName || 'upload.png')
      } else {
        headers['Content-Type'] = 'application/json'
        body = JSON.stringify(payload)
      }
      return fetch(this.chatMediaUrl(this.isImageEditMode ? 'images/edits' : 'images/generations'), {
        method: 'POST',
        headers,
        body,
        signal: controller ? controller.signal : undefined
      }).then(r => {
        if (timeoutId) clearTimeout(timeoutId)
        if (r.ok) return r.json()
        return r.text().then(t => {
          var errMsg = '生图请求失败 (' + r.status + ')'
          try {
            var parsed = JSON.parse(t)
            errMsg = (parsed.error && parsed.error.message) || parsed.message || parsed.detail || errMsg
          } catch (e) {
            if (t) errMsg = t
          }
          throw new Error(errMsg)
        })
      }).catch(err => {
        if (timeoutId) clearTimeout(timeoutId)
        if (err && err.name === 'AbortError') {
          throw new Error('生图等待超过 10 分钟，请稍后重试')
        }
        if (err && err.message === 'Failed to fetch') {
          throw new Error('生图请求连接失败，请检查网络、API 服务或代理超时配置')
        }
        throw err
      }).then(result => {
        if (!result || !Array.isArray(result.data) || result.data.length === 0) {
          throw new Error('生图结果为空，请稍后重试')
        }
        return result
      })
    },
    buildImageResultItems: function (session, data) {
      var tasks = data.map((item, i) => {
        var key = session.id + '_result_' + Date.now() + '_' + i
        var src = 'data:' + (item.mime_type || 'image/png') + ';base64,' + item.b64_json
        this.$set(this.runtimeImageMap, key, src)
        return saveImageCache(key, src).then(() => ({ cacheKey: key, mimeType: item.mime_type }))
      })
      return Promise.all(tasks)
    },
    hydrateSessionImages: function (session) {
      if (!session) return
      var keys = collectSessionImageCacheKeys(session)
      keys.forEach(key => {
        if (!this.runtimeImageMap[key]) {
          getImageCache(key).then(src => { if (src) this.$set(this.runtimeImageMap, key, src) })
        }
      })
    },
    triggerEditImagePick: function () { this.$refs.editImageInput.click() },
    handleEditImageSelected: function (e) {
      var file = e.target.files[0]
      if (!file) return
      var reader = new FileReader()
      reader.onload = r => {
        this.editImageFile = file
        this.editImageName = file.name || 'upload.png'
        this.editImagePreviewUrl = r.target.result
      }
      reader.readAsDataURL(file)
    },
    clearEditImage: function () {
      this.editImageFile = null
      this.editImagePreviewUrl = ''
      this.editImageName = ''
      if (this.$refs.editImageInput) this.$refs.editImageInput.value = ''
    },
    triggerVideoReferencePick: function () {
      if (this.$refs.videoReferenceInput) this.$refs.videoReferenceInput.click()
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
      if (this.$refs.videoReferenceInput) this.$refs.videoReferenceInput.value = ''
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
      var session = this.ensureCurrentSession()
      session.videoOptions = {
        mode: this.videoActionMode,
        seconds: this.selectedVideoSeconds,
        size: this.selectedVideoSize,
        resolution: this.selectedVideoResolution,
        preset: this.selectedVideoPreset
      }
      session.messages.push({
        role: 'user',
        content: prompt,
        timestamp: Date.now(),
        requestKind: this.isVideoImageMode ? 'image_to_video' : 'text_to_video',
        localImageCacheKey: sourceCacheKey || '',
        localImageName: sourceName || ''
      })
      session.updatedAt = Date.now()
      if (session.messages.length === 1) autoTitle(session)
      session.messages.push({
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
      saveSession(session, this.storageNamespace)
      this.refreshSessions()
      return session
    },
    handleGenerateTextToVideo: function () {
      var prompt = this.inputText.trim()
      var session = this.pushVideoGenerationMessages(prompt)
      var self = this
      this.inputText = ''
      this.errorMsg = ''
      this.videoGenerating = true
      this.sendTextToVideoRequest(prompt).then(function (result) {
        return self.finishVideoFromResponse(session, prompt, result)
      }).catch(function (err) {
        self.failVideoResult(session, err && err.message ? err.message : '视频生成失败，请稍后重试')
      })
    },
    handleGenerateImageToVideo: function () {
      if (!this.videoReferenceFile || !this.videoReferencePreviewUrl) return
      if (!this.canSend || !this.isVideoImageMode) return
      var prompt = this.inputText.trim()
      var session = this.ensureCurrentSession()
      this.errorMsg = ''
      var sourceCacheKey = session.id + '_video_source_' + Date.now()
      var sourceName = this.videoReferenceName || 'reference.png'
      this.$set(this.runtimeImageMap, sourceCacheKey, this.videoReferencePreviewUrl)
      saveImageCache(sourceCacheKey, this.videoReferencePreviewUrl)
      var imageFile = this.videoReferenceFile
      var imageName = this.videoReferenceName
      this.clearVideoReference()
      session = this.pushVideoGenerationMessages(prompt, sourceCacheKey, sourceName)
      var self = this
      this.inputText = ''
      this.errorMsg = ''
      this.videoGenerating = true
      this.sendImageToVideoRequest(prompt, imageFile, imageName).then(function (result) {
        return self.finishVideoFromResponse(session, prompt, result)
      }).catch(function (err) {
        self.failVideoResult(session, err && err.message ? err.message : '视频生成失败，请稍后重试')
      })
    },
    finishVideoFromResponse: function (session, prompt, result) {
      var videoUrl = this.resolveVideoContentUrl(result && result.content_url)
      var self = this
      if (!videoUrl) {
        return Promise.reject(new Error('视频生成结果缺少可播放地址'))
      }
      return this.resolveVideoDisplayUrl(videoUrl).then(function (displayUrl) {
        self.finishVideoResult(session, {
          prompt: prompt,
          text: '视频已生成完成',
          url: displayUrl || videoUrl,
          contentUrl: videoUrl,
          videoCacheKey: videoUrl,
          usage: (result && result.usage) || {},
          videoId: (result && result.id) || ''
        })
      })
    },
    finishVideoResult: function (session, payload) {
      var usage = payload.usage || {}
      var chargedCredits = Number(
        usage.image_credits_charged !== undefined
          ? usage.image_credits_charged
          : this.currentVideoCreditCost
      )
      var lastMsg = session.messages[session.messages.length - 1]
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
      session.updatedAt = Date.now()
      saveSession(session, this.storageNamespace)
      this.refreshSessions()
      this.imageCreditBalance = Math.max(0, Number(this.imageCreditBalance || 0) - chargedCredits)
      this.loadBalance()
    },
    failVideoResult: function (session, message) {
      var lastMsg = session.messages[session.messages.length - 1]
      if (lastMsg && lastMsg.role === 'assistant') session.messages.pop()
      this.videoGenerating = false
      this.abortController = null
      this.errorMsg = message
      session.updatedAt = Date.now()
      saveSession(session, this.storageNamespace)
      this.refreshSessions()
      this.loadBalance()
    },
    buildVideoFormData: function (prompt) {
      var formData = new FormData()
      formData.append('model', this.currentModel)
      formData.append('prompt', prompt)
      formData.append('seconds', String(this.selectedVideoSeconds))
      formData.append('size', this.selectedVideoSize)
      formData.append('resolution_name', this.selectedVideoResolution)
      formData.append('preset', this.selectedVideoPreset)
      return formData
    },
    sendTextToVideoRequest: function (prompt) {
      return this.sendVideoFormRequest(this.buildVideoFormData(prompt))
    },
    sendImageToVideoRequest: function (prompt, imageFile, imageName) {
      if (!imageFile) return Promise.reject(new Error('参考图不存在，请重新上传'))
      var formData = this.buildVideoFormData(prompt)
      formData.append('input_reference[]', imageFile, imageName || imageFile.name || 'reference.png')
      return this.sendVideoFormRequest(formData)
    },
    sendVideoFormRequest: function (formData) {
      var controller = typeof AbortController !== 'undefined' ? new AbortController() : null
      var timeoutId = null
      if (controller) {
        timeoutId = setTimeout(function () {
          controller.abort()
        }, VIDEO_REQUEST_TIMEOUT_MS)
        this.abortController = controller
      }
      var headers = this.chatHeaders()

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
              if (text) errMsg = text
            }
            throw new Error(errMsg)
          })
        }
        return response.json()
      }).catch(function (err) {
        if (timeoutId) clearTimeout(timeoutId)
        if (err && err.name === 'AbortError') throw new Error('视频生成等待超过 20 分钟，请稍后重试')
        if (err && err.message === 'Failed to fetch') throw new Error('视频生成请求连接失败，请检查网络或代理超时配置')
        throw err
      }).then(function (result) {
        if (!result || !result.content_url) throw new Error('视频生成结果为空，请稍后重试')
        return result
      })
    },
    resolveVideoContentUrl: function (url) {
      if (!url) return ''
      if (/^https?:\/\//i.test(url)) return url
      return this.relayBase + (url.charAt(0) === '/' ? url : '/' + url)
    },
    resolveVideoDisplayUrl: function (url) {
      if (!url) return Promise.resolve('')
      if (this.runtimeVideoMap[url]) return Promise.resolve(this.runtimeVideoMap[url])
      var self = this
      return this.fetchChatVideo(url).then(function (response) {
        if (!response.ok) return ''
        return response.blob()
      }).then(function (blob) {
        if (!blob) return ''
        var objectUrl = URL.createObjectURL(blob)
        self.$set(self.runtimeVideoMap, url, objectUrl)
        return objectUrl
      }).catch(function () {
        return ''
      })
    },
    collectSessionVideoContentUrls: function (session) {
      var urls = []
      var messages = (session && session.messages) || []
      messages.forEach(function (message) {
        var videos = (message && message.videos) || []
        videos.forEach(function (video) {
          var url = video && (video.videoCacheKey || video.contentUrl)
          if (url && urls.indexOf(url) === -1) urls.push(url)
        })
      })
      return urls
    },
    hydrateSessionVideos: function (session) {
      if (!session) return Promise.resolve()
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
    handlePreviewCachedImage: function (data) {
      this.imagePreviewSrc = this.runtimeImageMap[data.cacheKey]
      this.imagePreviewName = data.name
      this.imagePreviewVisible = true
    },
    closeImagePreview: function () { this.imagePreviewVisible = false },
    downloadPreviewImage: function () {
      var a = document.createElement('a')
      a.href = this.imagePreviewSrc
      a.download = (this.imagePreviewName || 'image') + '.png'
      a.click()
    },
    handleOpenCachedImage: function (key) {
      var src = this.runtimeImageMap[key]
      if (src) {
        this.imagePreviewSrc = src
        this.imagePreviewName = 'image_' + Date.now()
        this.imagePreviewVisible = true
      }
    },
    handleDownloadCachedImage: function (data) {
      var src = this.runtimeImageMap[data.cacheKey]
      if (src) {
        var a = document.createElement('a')
        a.href = src
        a.download = data.name + '.png'
        a.click()
      }
    },
    handleEditGeneratedImage: function (data) {
      if (this.chatBusy) return
      if (!this.supportsImageEdit) return this.$message.warning('请先选择支持编辑的模型分组')
      const src = this.runtimeImageMap[data.cacheKey]
      if (!src) return this.$message.warning('图片缓存不存在，请重新生成')
      this.imageActionMode = 'edit'
      this.editImagePreviewUrl = src
      this.editImageName = data.name || 'image.png'
      const bytes = Uint8Array.from(atob(src.split(',')[1]), c => c.charCodeAt(0))
      this.editImageFile = new File([bytes], this.editImageName, { type: src.slice(5, src.indexOf(';')) })
      this.$message.info('已选择图片，请输入编辑要求')
    },
    handleRegenerateImage: function (data) {
      if (this.chatBusy) return
      this.inputText = data.prompt
      this.imageActionMode = 'generate'
      this.$message.info('已回填提示词，请确认模型和分组后发送')
    }
  }
}
</script>

<style lang="less" scoped>
.mobile-chat {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #f5f7fa;
  color: #1a1a2e;
  position: relative;
  overflow: hidden;
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px;
  background: rgba(255, 255, 255, 0.8);
  border-bottom: 1px solid rgba(0,0,0,0.05);
  z-index: 100;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.menu-btn {
  padding: 0;
  font-size: 20px;
  color: #1a1a2e;
}

.model-info-container {
  display: flex;
  align-items: center;
  gap: 10px;
  background: rgba(0, 0, 0, 0.04);
  padding: 4px 8px 4px 10px;
  border-radius: 12px;
  cursor: pointer;
  min-width: 0;
  transition: background-color 0.2s, border-color 0.2s, color 0.2s, box-shadow 0.2s, transform 0.2s;
  
  &:active {
    background: rgba(0, 0, 0, 0.08);
    transform: scale(0.98);
  }
}

.model-info {
  min-width: 0;
  flex: 1;
}

.model-name {
  font-size: 14px;
  font-weight: 700;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  color: #1a1a2e;
}

.model-status {
  font-size: 10px;
  color: #8c8c8c;
  display: flex;
  align-items: center;
  gap: 4px;
  margin-top: -2px;
}

.status-dot {
  width: 6px; height: 6px; border-radius: 50%; background: #ff4d4f;
  &--active { background: #52c41a; }
}

.switch-model-btn {
  border-radius: 8px;
  font-size: 11px;
  height: 22px;
  padding: 0 8px;
  border: none;
  background: rgba(99, 102, 241, 0.1);
  color: #6366f1;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.balance-tag {
  background: rgba(250, 173, 20, 0.1);
  color: #ad6800;
  padding: 2px 8px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 700;
}

.home-btn {
  padding: 0;
  font-size: 20px;
  color: #1a1a2e;
}

.new-chat-btn {
  padding: 0;
  font-size: 20px;
  color: #6366f1;
}

.chat-content {
  flex: 1;
  overflow-y: auto;
  padding: 16px 12px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  -webkit-overflow-scrolling: touch;
}

.welcome-screen {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding-top: 60px;
  text-align: center;
}

.welcome-icon {
  font-size: 48px;
  color: #6366f1;
  margin-bottom: 16px;
  opacity: 0.2;
}

.welcome-title { font-size: 20px; font-weight: 800; margin-bottom: 8px; }
.welcome-desc { color: #8c8c8c; font-size: 14px; max-width: 240px; }

.bottom-spacer { height: 120px; flex-shrink: 0; }

.chat-input-container {
  position: absolute;
  bottom: 0; left: 0; right: 0;
  background: rgba(255, 255, 255, 0.9);
  padding: 12px 16px calc(12px + env(safe-area-inset-bottom));
  border-top: 1px solid rgba(0,0,0,0.05);
  transition: background-color 0.3s, border-color 0.3s, color 0.3s, box-shadow 0.3s, transform 0.3s;
}

.image-mobile-toolbar {
  margin-bottom: 12px;
}

.toolbar-scroll {
  display: flex;
  gap: 12px;
  overflow-x: auto;
  padding: 2px 0 6px;
  margin: 0 -16px; /* Offset parent padding */
  padding-left: 16px;
  &::-webkit-scrollbar { display: none; }
}

.toolbar-spacer {
  flex-shrink: 0;
  width: 16px; /* Padding for the right side of scroll */
}

.toolbar-item {
  display: flex;
  align-items: center;
  gap: 6px;
  white-space: nowrap;
  background: #f0f2f5;
  padding: 4px 10px;
  border-radius: 8px;
  .label { font-size: 12px; color: #8c8c8c; }
}

.mobile-edit-preview {
  margin-bottom: 12px;
  .preview-card {
    position: relative;
    width: 60px; height: 60px;
    border-radius: 8px; overflow: hidden;
    img { width: 100%; height: 100%; object-fit: cover; }
    .preview-close {
      position: absolute; top: -5px; right: -5px;
      font-size: 18px; color: #ff4d4f; background: #fff; border-radius: 50%;
    }
  }
}

.input-wrapper {
  display: flex;
  align-items: flex-end;
  gap: 10px;
}

.upload-btn {
  flex-shrink: 0;
  margin-bottom: 4px;
  background: #f0f2f5;
  border: none;
}

.mobile-textarea {
  flex: 1;
  background: #f0f2f5;
  border: none;
  border-radius: 20px;
  padding: 8px 16px;
  font-size: 16px;
  line-height: 1.4;
  &:focus { box-shadow: none; }
}

.mobile-send-btn, .mobile-stop-btn {
  flex-shrink: 0;
  margin-bottom: 2px;
  width: 36px; height: 36px;
  font-size: 18px;
}

.scroll-bottom-btn {
  position: absolute;
  right: 16px;
  bottom: 140px;
  width: 36px; height: 36px;
  background: #fff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  color: #6366f1;
  z-index: 90;
}

.error-bubble {
  align-self: center;
  background: rgba(255, 77, 79, 0.1);
  color: #ff4d4f;
  padding: 8px 16px;
  border-radius: 10px;
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.ml-2 { margin-left: 8px; }

/* Modal & Drawer optimizations */
/deep/ .mobile-session-drawer .ant-drawer-body {
  padding: 0;
  background: #f5f7fa;
  display: flex;
  flex-direction: column;
}

/deep/ .mobile-session-drawer .session-list {
  flex: 1;
  overflow-y: auto;
}

.drawer-footer {
  padding: 16px;
  background: #fff;
  border-top: 1px solid rgba(0,0,0,0.05);
}

/deep/ .mobile-model-modal {
  display: flex;
  align-items: center;
  justify-content: center;
  pointer-events: none;
  
  .ant-modal {
    top: 0;
    padding-bottom: 0;
    pointer-events: auto;
    margin: 0 auto;
  }
  
  .ant-modal-content {
    display: flex;
    flex-direction: column;
    max-height: 85vh;
    border-radius: 20px;
    overflow: hidden;
  }
  
  .ant-modal-body {
    padding: 12px;
    overflow-y: auto;
    flex: 1;
  }
  
  .ant-modal-header {
    padding: 14px 20px;
    border-bottom: 1px solid rgba(0,0,0,0.05);
  }
}

/* Fullscreen Preview */
/deep/ .mobile-fullscreen-preview {
  .ant-modal-content {
    background: #000;
    box-shadow: none;
  }
  .ant-modal-close {
    display: none;
  }
  .ant-modal-body {
    padding: 0;
    height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
  }
}

.fullscreen-preview-body {
  position: relative;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;

  .preview-img {
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;
    transition: transform 0.3s;
  }
}

.preview-overlay-actions {
  position: absolute;
  bottom: 40px;
  left: 0;
  right: 0;
  display: flex;
  justify-content: center;
  gap: 20px;
  padding: 0 20px;

  .ant-btn {
    background: rgba(255, 255, 255, 0.2);
    border: 1px solid rgba(255, 255, 255, 0.3);
    color: #fff;
    height: 40px;
    padding: 0 24px;
    
    &:active {
      background: rgba(255, 255, 255, 0.4);
    }
  }
}
</style>

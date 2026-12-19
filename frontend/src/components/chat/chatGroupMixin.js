import { getChatCatalog } from '@/api/chat'
import { getToken } from '@/utils/auth'
import { saveSession } from '@/utils/chatStorage'
import { selectChatGroup, siteChatUrl, siteVideoUrl } from '@/utils/chatGroup'
import ChatGroupSelector from './ChatGroupSelector.vue'

export default {
  components: { ChatGroupSelector },
  data() {
    return { currentGroupId: null, catalogLoading: false, catalogError: '' }
  },
  computed: {
    chatBusy() {
      return this.streaming || this.imageGenerating || this.videoGenerating
    },
    chatModel() {
      return this.resolveModelMeta(this.currentModel, this.currentChannelId)
    },
    chatGroups() {
      return (this.chatModel && this.chatModel.groups) || []
    },
    selectedGroup() {
      return this.chatGroups.find(group => group.id === this.currentGroupId)
    },
    currentModelMeta() {
      if (!this.selectedGroup) return this.chatModel
      const { api_type, supports_image_edit, image_workbench_capabilities, video_workbench_capabilities } = this.selectedGroup
      return {
        ...this.chatModel, api_type, supports_image_edit, image_workbench_capabilities, video_workbench_capabilities,
        image_size_capabilities: image_workbench_capabilities?.resolution_options || this.chatModel.image_size_capabilities
      }
    },
    routeHint() {
      if (this.isAdmin) return this.apiKey ? '' : '正在准备中…'
      if (this.catalogLoading) return '正在加载模型和分组…'
      if (this.catalogError) return this.catalogError
      if (!this.modelList.length) return '暂无可用模型，请稍后刷新'
      if (!this.chatModel) return '原模型已不可用，请重新选择模型'
      if (!this.selectedGroup) {
        return this.currentGroupId ? '原分组已不可用，请重新选择分组' : '请先选择模型分组'
      }
      return ''
    },
    groupSelectorProps() {
      return {
        value: this.selectedGroup && this.selectedGroup.id,
        groups: this.chatGroups,
        loading: this.catalogLoading,
        disabled: this.chatBusy,
        showMultiplier: !!this.chatModel && this.chatModel.model_type === 'chat' && this.chatModel.billing_type === 'token'
      }
    },
    videoCapabilities() {
      return (this.selectedGroup && this.selectedGroup.video_workbench_capabilities) || {}
    }
  },
  methods: {
    async loadChatCatalog() {
      if (this.catalogLoading || this.chatBusy) return
      this.catalogLoading = true
      this.catalogError = ''
      try {
        const { data } = await getChatCatalog()
        this.modelList = data || []
        if (!this.currentModel && this.modelList.length) this.currentModel = this.modelList[0].model_name
        this.restoreChatGroup(this.currentGroupId)
      } catch (error) {
        this.catalogError = '模型加载失败，请刷新分组重试'
      } finally {
        this.catalogLoading = false
      }
    },
    restoreChatGroup(savedId) {
      if (this.isAdmin) return
      const group = selectChatGroup(this.chatGroups, savedId)
      this.currentGroupId = group ? group.id : (savedId || null)
      if (group) {
        this.ensureImageOptionsForCurrentModel()
        this.ensureVideoOptionsForCurrentModel()
      }
    },
    selectGroup(id) {
      if (this.chatBusy || !this.chatGroups.some(group => group.id === id)) return
      this.errorMsg = ''
      this.restoreChatGroup(id)
      this.rememberChatRoute()
    },
    rememberChatRoute() {
      if (this.isAdmin || !this.currentSession || !this.selectedGroup) return
      this.currentSession.model = this.currentModel
      this.currentSession.groupId = this.currentGroupId
      saveSession(this.currentSession, this.storageNamespace)
    },
    chatHeaders() {
      if (this.isAdmin) return { Authorization: 'Bearer ' + this.apiKey }
      return { Authorization: 'Bearer ' + getToken(), 'X-Site-Host': window.location.host }
    },
    chatMediaUrl(endpoint) {
      if (this.isAdmin) return this.runtimeRelayBase + '/v1/' + endpoint
      return siteChatUrl(this.currentGroupId, endpoint)
    },
    fetchChatVideo(url) {
      const target = this.isAdmin ? url : siteVideoUrl(url)
      if (!target) return Promise.reject(new Error('视频地址无效'))
      return fetch(target, { headers: this.chatHeaders() })
    }
  }
}

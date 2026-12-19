<template>
  <div class="media-workbench">
    <section class="media-topbar">
      <div>
        <h1>媒体工作台</h1>
        <p>生图、参考图生图与视频生成的专属工作区，支持预览、下载和最近调用成功率监控。</p>
      </div>
      <div class="media-status-row">
        <div class="media-status-card">
          <span class="status-dot dot-credit"></span>
          <span class="status-name">媒体积分</span>
          <strong>{{ formatCredit(imageCreditBalance) }}</strong>
        </div>
        <div
          v-for="item in healthItems"
          :key="item.key"
          class="media-status-card"
        >
          <span class="status-dot" :class="'dot-' + (item.health_level || 'unknown')"></span>
          <span class="status-name">{{ item.label }}</span>
          <strong>{{ item.request_count ? item.success_rate + '%' : '暂无' }}</strong>
          <small v-if="item.request_count">({{ item.request_count }} 次)</small>
        </div>
      </div>
    </section>

    <main class="media-layout">
      <aside class="media-controls">
        <a-radio-group v-model="mode" button-style="solid" class="mode-switch" :disabled="busy">
          <a-radio-button value="image">生图</a-radio-button>
          <a-radio-button value="video">视频</a-radio-button>
        </a-radio-group>

        <div class="field-block">
          <label>模型</label>
          <a-select v-if="mode === 'image'" v-model="selectedImageModel" style="width: 100%" :getPopupContainer="(triggerNode) => triggerNode.parentNode">
            <a-select-option v-for="model in imageModels" :key="model.model_name" :value="model.model_name">
              {{ model.display_name || model.model_name }}
            </a-select-option>
          </a-select>
          <a-select v-else v-model="selectedVideoModel" style="width: 100%" :getPopupContainer="(triggerNode) => triggerNode.parentNode">
            <a-select-option v-for="model in videoModels" :key="model.model_name" :value="model.model_name">
              {{ model.display_name || model.model_name }}
            </a-select-option>
          </a-select>
        </div>

        <div class="field-block">
          <label>提示词</label>
          <div class="prompt-input-wrapper">
            <a-textarea
              v-model="prompt"
              :maxLength="2000"
              :autoSize="{ minRows: 5, maxRows: 8 }"
              :placeholder="promptPlaceholder"
            />
            <div class="prompt-footer">
              <span class="prompt-char-count">{{ prompt.length }} / 2000</span>
              <button v-if="prompt" type="button" class="btn-clear-prompt" @click="prompt = ''">
                <a-icon type="close-circle" /> 清除
              </button>
            </div>
          </div>
        </div>

        <template v-if="mode === 'image'">
          <div class="field-block">
            <label>图片模式</label>
            <a-radio-group v-model="imageMode" button-style="solid" class="image-mode-switch">
              <a-radio-button value="text">文生图</a-radio-button>
              <a-radio-button value="reference" :disabled="!currentImageSupportsEdit">参考图编辑/合成</a-radio-button>
            </a-radio-group>
            <div v-if="imageMode === 'reference'" class="field-hint">{{ imageEditHint }}</div>
          </div>

          <div v-if="imageMode === 'reference'" class="reference-panel" :class="{ filled: imageReferenceFiles.length }">
            <input ref="imageReferenceInput" type="file" accept="image/*" multiple class="hidden-input" @change="handleImageReferenceChange">
            <button type="button" class="reference-drop" @click="pickImageReference">
              <span><a-icon type="upload" /> 上传参考图</span>
            </button>
            <div v-if="imageReferenceFiles.length" class="reference-thumb-grid">
              <div v-for="item in imageReferenceFiles" :key="item.id" class="reference-thumb" @click="previewReference(item)">
                <img :src="item.url" :alt="item.name">
                <button type="button" class="reference-remove" @click.stop="removeImageReference(item.id)">
                  <a-icon type="close" />
                </button>
              </div>
            </div>
            <a-button v-if="imageReferenceFiles.length" size="small" @click="clearImageReference">清除参考图</a-button>
          </div>

          <div class="field-grid">
            <div class="field-block">
              <label>分辨率</label>
              <a-select v-model="imageSize">
                <a-select-option v-for="size in imageSizeOptions" :key="size" :value="size">
                  {{ size }}
                </a-select-option>
              </a-select>
            </div>
            <div class="field-block">
              <label>数量</label>
              <a-select v-model="imageCount">
                <a-select-option v-for="count in imageCountOptions" :key="count" :value="count">
                  {{ count }} 张
                </a-select-option>
              </a-select>
            </div>
          </div>
          <div class="field-block">
            <label>比例</label>
            <a-select
              v-model="aspectRatio"
              option-label-prop="label"
              :dropdownMatchSelectWidth="false"
              dropdownClassName="video-size-dropdown"
              :getPopupContainer="(triggerNode) => triggerNode.parentNode"
            >
              <a-select-option
                v-for="ratio in aspectRatios"
                :key="ratio.value"
                :value="ratio.value"
                :label="getImageAspectRatioLabel(ratio.value)"
              >
                <div class="video-size-option">
                  <a-icon :type="getImageAspectRatioIcon(ratio.value)" />
                  <span class="video-size-option-main">{{ ratio.value }}</span>
                  <span class="video-size-option-ratio">{{ getImageAspectRatioShort(ratio.value) }}</span>
                </div>
              </a-select-option>
            </a-select>
          </div>
          <div v-if="imageQualityOptions.length" class="field-block">
            <label>质量</label>
            <a-select v-model="imageQuality">
              <a-select-option v-for="option in imageQualityOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </a-select-option>
            </a-select>
          </div>
        </template>

        <template v-else>
          <div class="field-block">
            <label>视频模式</label>
            <a-radio-group v-model="videoMode" button-style="solid" class="video-mode-switch">
              <a-radio-button value="t2v" :disabled="!currentVideoSupportsText">文生视频</a-radio-button>
              <a-radio-button value="i2v" :disabled="!currentVideoSupportsImage">图生视频</a-radio-button>
              <a-radio-button value="r2v" :disabled="!currentVideoSupportsReference">参考生视频</a-radio-button>
            </a-radio-group>
            <div class="field-hint">
              {{ videoModeHint }}
            </div>
          </div>

          <div v-if="needsVideoReference" class="reference-panel" :class="{ filled: referenceFiles.length }">
            <input ref="referenceInput" type="file" accept="image/*" multiple class="hidden-input" @change="handleReferenceChange">
            <button type="button" class="reference-drop" @click="pickReference">
              <span><a-icon type="upload" /> {{ videoReferenceUploadLabel }}</span>
            </button>
            <div v-if="needsVideoReference && !referenceFiles.length" class="reference-required">
              {{ videoReferenceRequiredText }}
            </div>
            <div v-if="referenceFiles.length" class="reference-thumb-grid">
              <div v-for="item in referenceFiles" :key="item.id" class="reference-thumb" @click="previewReference(item)">
                <img :src="item.url" :alt="item.name">
                <button type="button" class="reference-remove" @click.stop="removeReference(item.id)">
                  <a-icon type="close" />
                </button>
              </div>
            </div>
            <a-button v-if="referenceFiles.length" size="small" @click="clearReference">清除参考图</a-button>
          </div>

          <div class="field-block duration-field">
            <div class="duration-label-row">
              <label>时长</label>
              <span class="duration-current">{{ videoSeconds }} 秒</span>
            </div>
            <a-slider
              class="duration-slider"
              :value="videoSeconds"
              :min="videoSecondsMin"
              :max="videoSecondsMax"
              :step="videoSecondsSliderStep"
              :marks="videoSecondsSliderMarks"
              :disabled="videoSecondsOptions.length <= 1"
              :tipFormatter="formatVideoSecondsTip"
              @change="handleVideoSecondsChange"
            />
            <div class="field-hint">{{ videoSecondsHint }}</div>
          </div>
          <div v-if="videoResolutionOptions.length" class="field-block">
            <label>清晰度</label>
            <a-select v-model="videoResolution">
              <a-select-option v-for="resolution in videoResolutionOptions" :key="resolution" :value="resolution">
                {{ resolution }}
              </a-select-option>
            </a-select>
          </div>
          <div class="field-block">
            <label>画面比例</label>
            <a-select
              v-model="videoAspectRatio"
              option-label-prop="label"
              :dropdownMatchSelectWidth="false"
              dropdownClassName="video-size-dropdown"
              :getPopupContainer="(triggerNode) => triggerNode.parentNode"
            >
              <a-select-option v-for="ratio in videoAspectRatioOptions" :key="ratio" :value="ratio" :label="getVideoAspectRatioLabel(ratio)">
                <div class="video-size-option">
                  <a-icon :type="getVideoAspectRatioIcon(ratio)" />
                  <span class="video-size-option-main">{{ ratio }}</span>
                  <span class="video-size-option-ratio">{{ getVideoAspectRatioSize(ratio) }}</span>
                </div>
              </a-select-option>
            </a-select>
          </div>
          <div v-if="currentVideoSupportsPreset" class="field-block">
            <label>预设</label>
            <a-select v-model="videoPreset">
              <a-select-option v-for="preset in videoPresetOptions" :key="preset.value" :value="preset.value">
                {{ preset.label }}
              </a-select-option>
            </a-select>
          </div>
        </template>

        <a-alert v-if="errorMessage" type="error" :message="errorMessage" show-icon />

        <div class="action-row">
          <div class="action-submit">
            <a-button type="primary" size="large" :loading="busy" :disabled="!canSubmit" @click="submit">
              <a-icon :type="mode === 'image' ? 'picture' : 'video-camera'" />
              {{ submitText }}
            </a-button>
            <span class="credit-estimate">当前预估 {{ formatCredit(estimatedCredits) }} 积分</span>
          </div>
          <a-button size="large" :disabled="busy || !results.length" @click="clearResults">
            清空结果
          </a-button>
        </div>
      </aside>

      <section class="media-results">
        <div v-if="busy" class="result-empty busy-box">
          <a-spin size="large" />
          <h3>{{ busyResultTitle }}</h3>
          <p>{{ busyResultDescription }}</p>
          <div v-if="mode === 'video'" class="video-task-live">
            <a-progress
              v-if="videoTaskProgress !== null"
              :percent="videoTaskProgress"
              :status="videoTaskIsCompleted ? 'success' : 'active'"
              :stroke-width="6"
            />
            <div class="video-task-meta">
              <span>{{ videoTaskStatusText }}</span>
              <span>已等待 {{ videoElapsedText }}</span>
            </div>
            <code v-if="activeVideoTaskId" class="video-task-id">任务 ID：{{ activeVideoTaskId }}</code>
          </div>
        </div>
        <div v-else-if="!results.length" class="result-empty">
          <a-icon type="appstore" />
          <h3>结果会显示在这里</h3>
          <p>生成后可直接预览、打开或下载。</p>
        </div>
        <div v-else class="result-grid" :class="{ 'video-grid': mode === 'video' }">
          <article v-for="item in results" :key="item.id" class="result-card">
            <div class="result-media-wrapper">
              <template v-if="item.type === 'image'">
                <button class="image-preview-btn" type="button" @click="previewImage(item)">
                  <img :src="item.url" :alt="item.name">
                </button>
                <div class="media-hover-overlay" @click="previewImage(item)">
                  <div class="overlay-actions">
                    <button class="action-icon-btn" title="预览" @click.stop="previewImage(item)">
                      <a-icon type="eye" />
                    </button>
                    <button class="action-icon-btn" title="下载" @click.stop="downloadItem(item)">
                      <a-icon type="download" />
                    </button>
                  </div>
                </div>
              </template>
              <template v-else>
                <video class="video-preview" :src="item.url" controls playsinline></video>
              </template>
            </div>
            <div class="result-meta">
              <div class="meta-info">
                <strong>{{ item.name }}</strong>
                <span>{{ item.meta }}</span>
              </div>
              <div v-if="item.type === 'video'" class="video-actions">
                <button class="action-btn-mini" @click="openItem(item)">
                  <a-icon type="eye" /> 打开
                </button>
                <button class="action-btn-mini" @click="downloadItem(item)">
                  <a-icon type="download" /> 下载
                </button>
              </div>
            </div>
          </article>
        </div>

        <a-collapse v-if="rawResponse" class="raw-collapse">
          <a-collapse-panel key="raw" header="原始响应">
            <pre>{{ rawResponse }}</pre>
          </a-collapse-panel>
        </a-collapse>
      </section>
    </main>

    <a-modal :visible="previewVisible" :footer="null" width="72vw" centered @cancel="previewVisible = false">
      <img v-if="previewImageUrl" :src="previewImageUrl" alt="preview" class="preview-modal-image">
    </a-modal>
  </div>
</template>

<script>
import { getChatModels } from '@/api/chat'
import { getBalance, getSiteConfig } from '@/api/user'
import { getMediaHealth } from '@/api/mediaWorkbench'
import { getUser, getChatApiKeyStorageKey } from '@/utils/auth'
import { prepareUserApiKey } from '@/utils/userApiKey'
import {
  clearMediaResults,
  createMediaResultId,
  getMediaAsset,
  getMediaResults,
  removeMediaResults,
  saveMediaAsset,
  saveMediaResult,
  dataUrlToBlob
} from '@/utils/mediaWorkbenchStorage'

const IMAGE_TIMEOUT_MS = 10 * 60 * 1000
const VIDEO_CREATE_TIMEOUT_MS = 300 * 1000
const VIDEO_POLL_TIMEOUT_MS = 600 * 1000
const VIDEO_DOWNLOAD_TIMEOUT_MS = 10 * 60 * 1000
const VIDEO_POLL_INTERVAL_MS = 3000
const VIDEO_COMPLETED_STATUSES = ['completed', 'succeeded', 'success', 'done']
const VIDEO_FAILED_STATUSES = ['failed', 'error', 'cancelled', 'canceled', 'expired']
const IMAGE_SIZE_OPTIONS = ['1K', '2K', '4K']
const VIDEO_SECONDS_OPTIONS = [6, 10, 12, 16, 20]
const VIDEO_SIZE_OPTIONS = ['720x1280', '1280x720', '1024x1024', '1024x1792', '1792x1024', '848x480', '1696x960', '1920x1080']
const VIDEO_ASPECT_RATIO_SIZE_MAP = {
  '1:1': '1024×1024',
  '16:9': '1280×720',
  '9:16': '720×1280',
  '4:3': '960×720',
  '3:4': '720×960',
  '3:2': '1080×720',
  '2:3': '720×1080'
}
const MAX_REFERENCE_FILES = 7
const MAX_CACHED_RESULTS = 20
const VIDEO_PRESET_OPTIONS = [
  { value: 'normal', label: '标准' },
  { value: 'fun', label: '趣味' },
  { value: 'spicy', label: '强表现' },
  { value: 'custom', label: '自定义' }
]
const VIDEO_MODEL_CAPABILITIES = {
  'grok-imagine-video-1.5': {
    supports_text_to_video: true,
    supports_image_to_video: true,
    supports_reference_to_video: true,
    reference_required: false,
    reference_max_count: 7,
    i2v_max_count: 1,
    seconds_options_without_reference: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    seconds_options_with_reference: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    seconds_options_i2v: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    seconds_options_r2v: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    aspect_ratio_options: ['1:1', '16:9', '9:16', '4:3', '3:4', '3:2', '2:3'],
    resolution_options: ['480p', '720p', '1080p'],
    r2v_resolution_options: ['480p', '720p'],
    default_seconds: 8,
    default_resolution: '480p',
    poll_timeout_seconds: 600,
    supports_preset: false
  },
  'grok-imagine-video': {
    supports_text_to_video: true,
    supports_image_to_video: true,
    supports_reference_to_video: true,
    reference_required: false,
    reference_max_count: 7,
    i2v_max_count: 1,
    seconds_options_without_reference: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    seconds_options_with_reference: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    seconds_options_i2v: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    seconds_options_r2v: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    aspect_ratio_options: ['1:1', '16:9', '9:16', '4:3', '3:4', '3:2', '2:3'],
    resolution_options: ['480p', '720p'],
    r2v_resolution_options: ['480p', '720p'],
    default_seconds: 8,
    default_resolution: '480p',
    poll_timeout_seconds: 600,
    supports_preset: false
  },
  'grok-video': {
    supports_text_to_video: true,
    supports_image_to_video: true,
    reference_required: false,
    reference_max_count: 7,
    seconds_options_without_reference: [4, 6, 8, 10, 12, 15],
    seconds_options_with_reference: [4, 6, 8, 10],
    aspect_ratio_options: ['1:1', '16:9', '9:16', '4:3', '3:4', '3:2', '2:3'],
    resolution_options: ['720p', '480p'],
    supports_preset: false
  },
  'grok-imagine-video-1.5-preview': {
    supports_text_to_video: false,
    supports_image_to_video: true,
    reference_required: true,
    reference_min_count: 1,
    reference_max_count: 1,
    seconds_options_without_reference: [],
    seconds_options_with_reference: [4, 6, 8, 10, 12, 15],
    aspect_ratio_options: ['16:9', '9:16'],
    resolution_options: ['720p', '480p'],
    supports_preset: false
  },
  'video-ds-2.0': {
    supports_text_to_video: true,
    supports_image_to_video: true,
    reference_required: false,
    reference_max_count: 1,
    seconds_options_without_reference: [15],
    seconds_options_with_reference: [15],
    aspect_ratio_options: ['16:9', '9:16', '1:1'],
    resolution_options: [],
    supports_preset: false
  },
  'video-ds-2.0-fast': {
    supports_text_to_video: true,
    supports_image_to_video: true,
    reference_required: false,
    reference_max_count: 1,
    seconds_options_without_reference: [15],
    seconds_options_with_reference: [15],
    aspect_ratio_options: ['16:9', '9:16', '1:1'],
    resolution_options: [],
    supports_preset: false
  }
}

export default {
  name: 'MediaWorkbench',
  data() {
    return {
      mode: 'image',
      models: [],
      selectedImageModel: '',
      selectedVideoModel: '',
      prompt: '',
      imageMode: 'text',
      imageSize: '1K',
      aspectRatio: 'auto',
      imageCount: 1,
      imageQuality: 'auto',
      videoSeconds: 8,
      videoMode: 't2v',
      videoSize: '1280x720',
      videoAspectRatio: '16:9',
      videoResolution: '480p',
      videoPreset: 'normal',
      activeVideoTaskId: '',
      videoTaskStage: '',
      videoTaskStatus: '',
      videoTaskPhase: '',
      videoTaskProgress: null,
      videoStartedAt: 0,
      videoElapsedSeconds: 0,
      videoElapsedTimer: null,
      videoTaskRunId: 0,
      videoTaskCancelled: false,
      videoRequestControllers: [],
      videoPollSleepTimer: null,
      videoPollSleepResolve: null,
      imageReferenceFiles: [],
      referenceFiles: [],
      apiKey: '',
      apiBase: '',
      imageCreditBalance: 0,
      health: {},
      busy: false,
      errorMessage: '',
      results: [],
      rawResponse: '',
      objectUrls: [],
      previewVisible: false,
      previewImageUrl: ''
    }
  },
  computed: {
    imageModels() {
      return this.models.filter(model => model.model_type === 'image')
    },
    videoModels() {
      return this.models.filter(model => model.model_type === 'video')
    },
    currentImageModelMeta() {
      return this.imageModels.find(model => model.model_name === this.selectedImageModel) || {}
    },
    currentImageCapability() {
      const serverCapabilities = this.currentImageModelMeta.image_workbench_capabilities
      if (serverCapabilities && typeof serverCapabilities === 'object' && Object.keys(serverCapabilities).length) {
        return serverCapabilities
      }
      return {
        supports_edit: !!this.currentImageModelMeta.supports_image_edit,
        resolution_options: this.currentImageModelMeta.image_size_capabilities || IMAGE_SIZE_OPTIONS,
        quality_options: [],
        aspect_ratio_options: [],
        n_options: [1, 2, 4],
        n_max: 4,
        edit_max_images: MAX_REFERENCE_FILES,
        default_quality: '',
        default_aspect_ratio: '1:1',
        default_resolution: '1K'
      }
    },
    currentImageSupportsEdit() {
      if (this.currentImageCapability.supports_edit === false) return false
      return !!(this.currentImageCapability.supports_edit || this.currentImageModelMeta.supports_image_edit)
    },
    imageEditHint() {
      const max = Number(this.currentImageCapability.edit_max_images || 5)
      if (max <= 1) return '上传 1 张图进行编辑。'
      return `上传 1 张为单图编辑，2–${max} 张为多图合成。`
    },
    currentVideoModelMeta() {
      return this.videoModels.find(model => model.model_name === this.selectedVideoModel) || {}
    },
    imageSizeOptions() {
      const fromCapability = Array.isArray(this.currentImageCapability.resolution_options)
        ? this.currentImageCapability.resolution_options.filter(Boolean)
        : []
      if (fromCapability.length) return fromCapability
      const rules = Array.isArray(this.currentImageModelMeta.image_resolution_rules)
        ? this.currentImageModelMeta.image_resolution_rules.filter(rule => Number(rule.enabled) === 1)
        : []
      if (rules.length) {
        return rules.map(rule => rule.resolution_code).filter(Boolean)
      }
      const capabilities = Array.isArray(this.currentImageModelMeta.image_size_capabilities)
        ? this.currentImageModelMeta.image_size_capabilities.filter(Boolean)
        : []
      return capabilities.length ? capabilities : ['1K', '2K']
    },
    aspectRatios() {
      const labels = {
        '1:1': '1:1 方图',
        '16:9': '16:9 横图',
        '9:16': '9:16 竖图',
        '3:2': '3:2 横图',
        '2:3': '2:3 竖图',
        '4:3': '4:3 横图',
        '3:4': '3:4 竖图',
        '2:1': '2:1 横幅',
        '1:2': '1:2 竖幅',
        '19.5:9': '19.5:9',
        '9:19.5': '9:19.5',
        '20:9': '20:9',
        '9:20': '9:20',
        '21:9': '21:9 超宽',
        '5:2': '5:2 超宽',
        auto: 'auto 自动'
      }
      const options = Array.isArray(this.currentImageCapability.aspect_ratio_options)
        ? this.currentImageCapability.aspect_ratio_options.filter(Boolean)
        : []
      const values = options.length ? options : ['1:1', '16:9', '9:16', '3:2', '2:3', '4:3', '3:4', 'auto']
      return values.map(value => ({ value, label: labels[value] || value }))
    },
    imageCountOptions() {
      const options = Array.isArray(this.currentImageCapability.n_options)
        ? this.currentImageCapability.n_options.map(item => Number(item)).filter(item => item > 0)
        : []
      if (options.length) return options
      const max = Number(this.currentImageCapability.n_max || 10)
      return Array.from({ length: Math.min(10, Math.max(1, max)) }, (_, index) => index + 1)
    },
    imageQualityOptions() {
      const options = Array.isArray(this.currentImageCapability.quality_options)
        ? this.currentImageCapability.quality_options.filter(Boolean)
        : []
      const labels = { low: '低', medium: '中', high: '高', auto: '自动' }
      return options.map(value => ({ value, label: labels[value] || value }))
    },
    videoSizeOptions() {
      const capabilities = Array.isArray(this.currentVideoModelMeta.video_size_capabilities)
        ? this.currentVideoModelMeta.video_size_capabilities
        : []
      return capabilities.length ? capabilities : VIDEO_SIZE_OPTIONS
    },
    videoPresetOptions() {
      return VIDEO_PRESET_OPTIONS
    },
    videoSecondsOptions() {
      let field = 'seconds_options_without_reference'
      if (this.videoMode === 'i2v') {
        field = Array.isArray(this.currentVideoCapability.seconds_options_i2v) && this.currentVideoCapability.seconds_options_i2v.length
          ? 'seconds_options_i2v'
          : 'seconds_options_with_reference'
      } else if (this.videoMode === 'r2v') {
        field = Array.isArray(this.currentVideoCapability.seconds_options_r2v) && this.currentVideoCapability.seconds_options_r2v.length
          ? 'seconds_options_r2v'
          : 'seconds_options_with_reference'
      }
      const capabilityOptions = Array.isArray(this.currentVideoCapability[field])
        ? this.currentVideoCapability[field].map(item => Number(item)).filter(item => item > 0)
        : []
      if (capabilityOptions.length) {
        return capabilityOptions
      }
      const capabilities = Array.isArray(this.currentVideoModelMeta.video_seconds_capabilities)
        ? this.currentVideoModelMeta.video_seconds_capabilities.map(item => Number(item)).filter(item => item > 0)
        : []
      return capabilities.length ? capabilities : VIDEO_SECONDS_OPTIONS
    },
    videoSecondsMin() {
      return this.videoSecondsOptions.length ? Math.min(...this.videoSecondsOptions) : 1
    },
    videoSecondsMax() {
      return this.videoSecondsOptions.length ? Math.max(...this.videoSecondsOptions) : 15
    },
    videoSecondsSliderStep() {
      const options = this.videoSecondsOptions
      if (options.length <= 1) return 1
      const min = Math.min(...options)
      const max = Math.max(...options)
      const consecutive = options.length === (max - min + 1) && options.every(item => Number.isInteger(Number(item)))
      return consecutive ? 1 : null
    },
    videoSecondsSliderMarks() {
      const options = this.videoSecondsOptions
      const marks = {}
      if (!options.length) return marks
      const labeled = options.length <= 8 ? options : [options[0], options[options.length - 1]]
      labeled.forEach(item => {
        marks[item] = String(item)
      })
      return marks
    },
    currentVideoCapability() {
      const serverCapabilities = this.currentVideoModelMeta.video_workbench_capabilities
      if (serverCapabilities && typeof serverCapabilities === 'object' && Object.keys(serverCapabilities).length) {
        return serverCapabilities
      }
      return VIDEO_MODEL_CAPABILITIES[this.selectedVideoModel] || {
        supports_text_to_video: true,
        supports_image_to_video: true,
        reference_required: false,
        reference_max_count: MAX_REFERENCE_FILES,
        seconds_options_without_reference: VIDEO_SECONDS_OPTIONS,
        seconds_options_with_reference: VIDEO_SECONDS_OPTIONS,
        aspect_ratio_options: ['16:9', '9:16', '1:1'],
        resolution_options: ['720p', '480p'],
        r2v_resolution_options: ['720p', '480p'],
        supports_preset: false,
        poll_timeout_seconds: 600
      }
    },
    currentVideoSupportsText() {
      return this.currentVideoCapability.supports_text_to_video !== false
    },
    currentVideoSupportsImage() {
      return this.currentVideoCapability.supports_image_to_video !== false
    },
    currentVideoSupportsReference() {
      return this.currentVideoCapability.supports_reference_to_video === true
    },
    isVideoImageRequired() {
      return !!this.currentVideoCapability.reference_required
    },
    needsVideoReference() {
      return this.videoMode === 'i2v' || this.videoMode === 'r2v'
    },
    videoReferenceMaxCount() {
      if (this.videoMode === 'i2v') {
        const i2vMax = Number(this.currentVideoCapability.i2v_max_count || 1)
        return Math.max(1, Math.min(1, i2vMax))
      }
      const value = Number(this.currentVideoCapability.reference_max_count || MAX_REFERENCE_FILES)
      return Math.max(1, Math.min(MAX_REFERENCE_FILES, value))
    },
    videoReferenceUploadLabel() {
      if (this.videoMode === 'i2v') return '上传 1 张图作为第一帧'
      return `上传参考图（最多 ${this.videoReferenceMaxCount} 张，不锁第一帧）`
    },
    videoReferenceRequiredText() {
      if (this.videoMode === 'i2v') return '图生视频必须上传恰好 1 张参考图作为第一帧。'
      return '参考生视频至少上传 1 张参考图。'
    },
    videoPollTimeoutMs() {
      const seconds = Number(this.currentVideoCapability.poll_timeout_seconds)
      if (Number.isFinite(seconds) && seconds > 0) return seconds * 1000
      return VIDEO_POLL_TIMEOUT_MS
    },
    videoAspectRatioOptions() {
      const options = Array.isArray(this.currentVideoCapability.aspect_ratio_options)
        ? this.currentVideoCapability.aspect_ratio_options.filter(Boolean)
        : []
      if (options.length) return options
      const fromSizes = this.videoSizeOptions.map(size => this.getVideoSizeRatio(size)).filter(Boolean)
      return Array.from(new Set(fromSizes.length ? fromSizes : ['16:9', '9:16', '1:1']))
    },
    videoResolutionOptions() {
      if (this.videoMode === 'r2v') {
        const r2v = Array.isArray(this.currentVideoCapability.r2v_resolution_options)
          ? this.currentVideoCapability.r2v_resolution_options.filter(Boolean)
          : []
        if (r2v.length) return r2v
      }
      return Array.isArray(this.currentVideoCapability.resolution_options)
        ? this.currentVideoCapability.resolution_options.filter(Boolean)
        : ['720p', '480p']
    },
    currentVideoSupportsPreset() {
      return !!this.currentVideoCapability.supports_preset
    },
    promptPlaceholder() {
      if (this.mode === 'image') return '描述画面主体、风格、镜头、光线和细节'
      if (this.videoMode === 'i2v') return '描述第一帧如何动起来、镜头运动和氛围'
      if (this.videoMode === 'r2v') return '描述参考图中的人物/物体如何出现在画面中，可用 <IMAGE_1> 引用'
      return '描述画面主体、运镜、动作和氛围'
    },
    videoModeHint() {
      const secondsText = this.videoSecondsOptions.length === 1 ? `，固定 ${this.videoSecondsOptions[0]} 秒` : ''
      if (this.videoMode === 'i2v') {
        return `图生视频会把上传的 1 张图当作第一帧再动画${secondsText}`
      }
      if (this.videoMode === 'r2v') {
        return `参考生视频参考人物/物体/场景，不锁第一帧；最多 ${this.videoReferenceMaxCount} 张${secondsText}`
      }
      if (!this.currentVideoSupportsText) {
        return `当前模型不支持纯文生视频${secondsText}`
      }
      return `文生视频只需提示词${secondsText}`
    },
    videoSecondsHint() {
      if (this.videoSecondsOptions.length <= 1) {
        return `当前模型固定 ${this.videoSecondsOptions[0] || this.videoSeconds} 秒。`
      }
      if (this.videoSecondsSliderStep === 1) {
        return `左右滑动选择 ${this.videoSecondsMin}–${this.videoSecondsMax} 秒。`
      }
      return `可选择 ${this.videoSecondsOptions.join('、')} 秒。`
    },
    healthItems() {
      const items = this.health.items || {}
      return [
        items.image_gpt_image_2 || this.emptyHealth('image_gpt_image_2', '生图'),
        items.video_grok || this.emptyHealth('video_grok', '视频生成')
      ]
    },
    submitText() {
      if (this.mode === 'video') return '生成视频'
      return this.imageMode === 'reference' ? '基于参考图生成' : '开始生图'
    },
    estimatedCredits() {
      if (this.mode === 'image') {
        const rules = Array.isArray(this.currentImageModelMeta.image_resolution_rules)
          ? this.currentImageModelMeta.image_resolution_rules.filter(rule => Number(rule.enabled) === 1)
          : []
        const matched = rules.find(rule => String(rule.resolution_code || '').toUpperCase() === String(this.imageSize || '').toUpperCase())
        const fallback = rules.find(rule => Number(rule.is_default) === 1) || rules[0]
        let perImage = Number(
          (matched && matched.credit_cost) ||
          (fallback && fallback.credit_cost) ||
          this.currentImageModelMeta.image_credit_multiplier ||
          0.5
        )
        if (!Number.isFinite(perImage) || perImage < 0) perImage = 0
        const count = Number(this.imageCount) || 1
        return perImage * count
      }
      const seconds = Number(this.videoSeconds) || 0
      const resolution = String(this.videoResolution || '').toLowerCase()
      const rates = this.currentVideoCapability.credit_per_second_by_resolution || {}
      let rate = Number(rates[resolution])
      if (!Number.isFinite(rate) || rate < 0) {
        rate = resolution === '1080p'
          ? 1
          : Number(this.currentVideoModelMeta.image_credit_multiplier || 0.5)
      }
      if (!Number.isFinite(rate) || rate < 0) rate = 0
      return rate * seconds
    },
    runtimeRelayBase() {
      const configured = String(this.apiBase || '').replace(/\/+$/, '').replace(/\/v1$/i, '')
      if (!configured || configured.indexOf('your-domain.com') !== -1) return ''
      if (process.env.NODE_ENV !== 'production') return ''
      if (configured === window.location.origin.replace(/\/+$/, '')) return ''
      return configured
    },
    storageNamespace() {
      const user = getUser() || {}
      return user.id ? `user_${user.id}` : 'anonymous'
    },
    busyResultTitle() {
      if (this.mode === 'image') return '正在生成图片'
      return this.videoTaskStage || '正在生成视频'
    },
    busyResultDescription() {
      if (this.mode === 'image') return '图片任务可能需要数分钟'
      return this.activeVideoTaskId
        ? '任务已提交到生成服务，通常需要 1 至数分钟，请保持页面打开'
        : '正在连接视频生成服务并提交任务'
    },
    videoTaskStatusText() {
      if (this.videoTaskPhase === 'finalizing') return '准备视频文件中'
      const statusLabels = {
        submitting: '提交中',
        queued: '排队中',
        pending: '排队中',
        submitted: '排队中',
        not_start: '排队中',
        in_progress: '生成中',
        processing: '生成中',
        running: '生成中',
        completed: '已完成',
        succeeded: '已完成',
        success: '已完成',
        done: '已完成'
      }
      return statusLabels[this.videoTaskStatus] || '等待生成服务响应'
    },
    videoTaskIsCompleted() {
      return VIDEO_COMPLETED_STATUSES.includes(this.videoTaskStatus)
    },
    videoElapsedText() {
      const totalSeconds = Math.max(0, Number(this.videoElapsedSeconds) || 0)
      const minutes = Math.floor(totalSeconds / 60)
      const seconds = totalSeconds % 60
      return minutes ? `${minutes} 分 ${seconds} 秒` : `${seconds} 秒`
    },
    canSubmit() {
      if (this.busy || !this.apiKey || !this.prompt.trim()) return false
      if (this.mode === 'image') {
        return !!this.selectedImageModel && (this.imageMode !== 'reference' || (this.currentImageSupportsEdit && this.imageReferenceFiles.length > 0))
      }
      if (!this.selectedVideoModel || !this.videoSecondsOptions.length || !this.videoAspectRatioOptions.length) return false
      if (this.videoMode === 't2v') return this.currentVideoSupportsText && !this.isVideoImageRequired
      if (this.videoMode === 'r2v') {
        return this.currentVideoSupportsReference && this.referenceFiles.length > 0
      }
      return this.currentVideoSupportsImage && this.referenceFiles.length > 0
    }
  },
  watch: {
    currentImageSupportsEdit(supported) {
      if (!supported && this.imageMode === 'reference') {
        this.imageMode = 'text'
      }
    },
    selectedImageModel() {
      this.applyImageCapabilityDefaults()
      if (!this.currentImageSupportsEdit && this.imageMode === 'reference') {
        this.imageMode = 'text'
      }
    },
    selectedVideoModel() {
      this.applyVideoCapabilityDefaults()
      this.ensureVideoOptions()
      this.ensureVideoModeAndReferences()
    },
    videoSecondsOptions() {
      this.ensureVideoOptions()
    },
    videoSizeOptions() {
      this.ensureVideoOptions()
    },
    videoAspectRatioOptions() {
      this.ensureVideoOptions()
    },
    videoResolutionOptions() {
      this.ensureVideoOptions()
    },
    videoMode() {
      this.ensureVideoOptions()
      this.ensureVideoModeAndReferences()
    },
    referenceFiles() {
      this.ensureVideoOptions()
    },
    videoReferenceMaxCount() {
      this.trimVideoReferencesToLimit()
    },
    isVideoImageRequired(required) {
      if (required && this.videoMode === 't2v') {
        this.videoMode = this.currentVideoSupportsImage ? 'i2v' : 'r2v'
      }
    },
    imageSizeOptions(options) {
      if (options.length && !options.includes(this.imageSize)) {
        this.imageSize = this.currentImageCapability.default_resolution || options[0]
      }
    },
    imageQualityOptions(options) {
      if (!options.length) return
      const values = options.map(item => item.value)
      if (!values.includes(this.imageQuality)) {
        this.imageQuality = this.currentImageCapability.default_quality || values[0]
      }
    },
    aspectRatios(options) {
      const values = (options || []).map(item => item.value)
      if (values.length && !values.includes(this.aspectRatio)) {
        this.aspectRatio = this.currentImageCapability.default_aspect_ratio || values[0]
      }
    },
    imageCountOptions(options) {
      if (options.length && !options.includes(this.imageCount)) {
        this.imageCount = this.currentImageCapability.default_n || options[0]
      }
    }
  },
  mounted() {
    this.loadInitialData()
  },
  beforeDestroy() {
    this.cancelActiveVideoTask()
    this.revokeObjectUrls()
    this.clearImageReference()
    this.clearReference()
  },
  methods: {
    async loadInitialData() {
      await Promise.all([
        this.loadModels(),
        this.loadBalance(),
        this.loadHealth(),
        this.loadSiteConfig(),
        this.loadApiKey(),
        this.loadCachedResults()
      ])
    },
    async loadCachedResults() {
      const cached = getMediaResults(this.storageNamespace)
      if (!cached.length) return
      const restored = []
      for (const item of cached) {
        const asset = await getMediaAsset(item.assetKey)
        if (!asset || !asset.value) continue
        const url = this.createAssetDisplayUrl(asset.value)
        if (!url) continue
        restored.push({
          id: item.id,
          type: item.type,
          url,
          name: item.name,
          meta: item.meta,
          assetKey: item.assetKey,
          rawResponse: item.rawResponse || '',
          createdAt: item.createdAt || Date.now()
        })
      }
      if (restored.length) {
        this.results = restored.slice(0, MAX_CACHED_RESULTS)
        this.rawResponse = restored[0].rawResponse || ''
      }
    },
    async loadModels() {
      try {
        const res = await getChatModels()
        this.models = Array.isArray(res.data) ? res.data : []
        const preferredImage = this.imageModels.find(model => model.model_name === 'grok-imagine-image-2.0') ||
          this.imageModels.find(model => model.model_name === 'grok-imagine-image') ||
          this.imageModels.find(model => model.model_name === 'gpt-image-2') ||
          this.imageModels[0]
        const preferredVideo = this.videoModels.find(model => model.model_name === 'grok-imagine-video-1.5') ||
          this.videoModels.find(model => model.model_name === 'grok-imagine-video') ||
          this.videoModels.find(model => model.model_name === 'grok-video') ||
          this.videoModels.find(model => model.model_name === 'grok-imagine-video-1.5-preview') ||
          this.videoModels.find(model => model.model_name === 'video-ds-2.0-fast') ||
          this.videoModels.find(model => model.model_name === 'video-ds-2.0') ||
          this.videoModels[0]
        this.selectedImageModel = preferredImage ? preferredImage.model_name : ''
        this.selectedVideoModel = preferredVideo ? preferredVideo.model_name : ''
      } catch (e) {
        this.models = []
        this.errorMessage = e.message || '模型列表加载失败，请刷新后重试'
      }
    },
    async loadApiKey(forceRefresh = false) {
      try {
        this.apiKey = await prepareUserApiKey({
          user: getUser(),
          isAdmin: false,
          storageKey: getChatApiKeyStorageKey(getUser(), false),
          keyName: 'Media Workbench Auto',
          forceRefresh
        })
        if (!this.apiKey) {
          this.errorMessage = 'API Key 准备失败，请在密钥管理中确认可用密钥'
        }
      } catch (e) {
        this.apiKey = ''
        this.errorMessage = e.message || 'API Key 准备失败，请稍后重试'
      }
    },
    async loadBalance() {
      try {
        const res = await getBalance()
        this.imageCreditBalance = Number((res.data || {}).image_credit_balance || 0)
      } catch (e) {
        this.imageCreditBalance = 0
      }
    },
    async loadHealth() {
      try {
        const res = await getMediaHealth({ window_hours: 24 })
        this.health = res.data || {}
      } catch (e) {
        this.health = {}
      }
    },
    async loadSiteConfig() {
      try {
        const res = await getSiteConfig()
        const config = res.data || {}
        this.apiBase = config.api_base_url || window.location.origin
      } catch (e) {
        this.apiBase = window.location.origin
      }
    },
    emptyHealth(key, label) {
      return {
        key,
        label,
        request_count: 0,
        success_rate: 0,
        health_level: 'unknown'
      }
    },
    applyImageCapabilityDefaults() {
      const cap = this.currentImageCapability || {}
      if (cap.default_resolution) this.imageSize = cap.default_resolution
      if (cap.default_aspect_ratio) this.aspectRatio = cap.default_aspect_ratio
      if (cap.default_quality) this.imageQuality = cap.default_quality
      if (cap.default_n) this.imageCount = cap.default_n
    },
    applyVideoCapabilityDefaults() {
      const cap = this.currentVideoCapability || {}
      if (cap.default_seconds) this.videoSeconds = cap.default_seconds
      if (cap.default_aspect_ratio) this.videoAspectRatio = cap.default_aspect_ratio
      if (cap.default_resolution) this.videoResolution = cap.default_resolution
    },
    ensureVideoOptions() {
      this.videoSeconds = this.normalizeVideoSeconds(this.videoSeconds)
      if (this.videoAspectRatioOptions.length && !this.videoAspectRatioOptions.includes(this.videoAspectRatio)) {
        this.videoAspectRatio = this.currentVideoCapability.default_aspect_ratio || this.videoAspectRatioOptions[0]
      }
      if (this.videoResolutionOptions.length && !this.videoResolutionOptions.includes(this.videoResolution)) {
        this.videoResolution = this.currentVideoCapability.default_resolution || this.videoResolutionOptions[0]
      }
      this.videoSize = this.getVideoAspectRatioSize(this.videoAspectRatio, false)
    },
    ensureVideoModeAndReferences() {
      if (this.isVideoImageRequired && this.videoMode === 't2v') {
        this.videoMode = this.currentVideoSupportsImage ? 'i2v' : 'r2v'
      } else if (this.videoMode === 't2v' && !this.currentVideoSupportsText) {
        this.videoMode = this.currentVideoSupportsImage ? 'i2v' : 'r2v'
      } else if (this.videoMode === 'i2v' && !this.currentVideoSupportsImage) {
        this.videoMode = this.currentVideoSupportsText ? 't2v' : 'r2v'
      } else if (this.videoMode === 'r2v' && !this.currentVideoSupportsReference) {
        this.videoMode = this.currentVideoSupportsText ? 't2v' : 'i2v'
      }
      this.trimVideoReferencesToLimit()
    },
    trimVideoReferencesToLimit() {
      if (!this.referenceFiles.length) return
      const limit = this.videoReferenceMaxCount
      if (this.referenceFiles.length <= limit) return
      const removed = this.referenceFiles.slice(limit)
      removed.forEach(item => {
        URL.revokeObjectURL(item.url)
        this.objectUrls = this.objectUrls.filter(url => url !== item.url)
      })
      this.referenceFiles = this.referenceFiles.slice(0, limit)
      this.errorMessage = `当前模型参考图最多支持 ${limit} 张，已保留前 ${limit} 张`
    },
    normalizeVideoSeconds(value) {
      const min = this.videoSecondsMin
      const max = this.videoSecondsMax
      const options = this.videoSecondsOptions
      const parsed = Number(value)
      if (!options.length) return 4
      if (!Number.isFinite(parsed)) return Number(this.currentVideoCapability.default_seconds || options[0])
      if (options.includes(parsed)) return parsed
      const lower = options.filter(item => item <= parsed)
      return lower.length ? lower[lower.length - 1] : min || max
    },
    handleVideoSecondsChange(value) {
      this.videoSeconds = this.normalizeVideoSeconds(value)
    },
    formatVideoSecondsTip(value) {
      return `${value} 秒`
    },
    formatCredit(value) {
      const num = Number(value || 0)
      return Number.isInteger(num) ? String(num) : num.toFixed(3).replace(/0+$/, '').replace(/\.$/, '')
    },
    pickReference() {
      this.$refs.referenceInput && this.$refs.referenceInput.click()
    },
    pickImageReference() {
      this.$refs.imageReferenceInput && this.$refs.imageReferenceInput.click()
    },
    handleImageReferenceChange(event) {
      this.addReferenceFiles('image', event.target.files)
      event.target.value = ''
    },
    clearImageReference() {
      this.imageReferenceFiles.forEach(item => URL.revokeObjectURL(item.url))
      this.objectUrls = this.objectUrls.filter(url => !this.imageReferenceFiles.some(item => item.url === url))
      this.imageReferenceFiles = []
      if (this.$refs.imageReferenceInput) {
        this.$refs.imageReferenceInput.value = ''
      }
    },
    removeImageReference(id) {
      this.removeReferenceFile('image', id)
    },
    handleReferenceChange(event) {
      this.addReferenceFiles('video', event.target.files)
      event.target.value = ''
    },
    clearReference() {
      this.referenceFiles.forEach(item => URL.revokeObjectURL(item.url))
      this.objectUrls = this.objectUrls.filter(url => !this.referenceFiles.some(item => item.url === url))
      this.referenceFiles = []
      if (this.$refs.referenceInput) {
        this.$refs.referenceInput.value = ''
      }
    },
    removeReference(id) {
      this.removeReferenceFile('video', id)
    },
    addReferenceFiles(kind, fileList) {
      const current = kind === 'image' ? this.imageReferenceFiles : this.referenceFiles
      const files = Array.from(fileList || []).filter(file => file && (!file.type || file.type.indexOf('image/') === 0))
      if (!files.length) {
        this.errorMessage = '请上传图片文件'
        return
      }
      const maxFiles = kind === 'video'
        ? this.videoReferenceMaxCount
        : Number(this.currentImageCapability.edit_max_images || 5)
      const available = Math.max(0, maxFiles - current.length)
      if (available <= 0) {
        this.errorMessage = `参考图最多支持 ${maxFiles} 张`
        return
      }
      const nextItems = files.slice(0, available).map(file => {
        const url = URL.createObjectURL(file)
        this.objectUrls.push(url)
        return {
          id: `${kind}-ref-${Date.now()}-${Math.random().toString(16).slice(2)}`,
          file,
          name: file.name || 'reference.png',
          url
        }
      })
      if (kind === 'image') {
        this.imageReferenceFiles = current.concat(nextItems)
      } else {
        this.referenceFiles = current.concat(nextItems)
      }
      if (files.length > available) {
        this.errorMessage = `参考图最多支持 ${maxFiles} 张，已添加前 ${available} 张`
      } else {
        this.errorMessage = ''
      }
    },
    removeReferenceFile(kind, id) {
      const current = kind === 'image' ? this.imageReferenceFiles : this.referenceFiles
      const target = current.find(item => item.id === id)
      if (target) {
        URL.revokeObjectURL(target.url)
        this.objectUrls = this.objectUrls.filter(url => url !== target.url)
      }
      const next = current.filter(item => item.id !== id)
      if (kind === 'image') {
        this.imageReferenceFiles = next
      } else {
        this.referenceFiles = next
      }
    },
    buildImageRequestBody() {
      const body = {
        model: this.selectedImageModel,
        prompt: this.prompt.trim(),
        response_format: 'b64_json',
        image_size: this.imageSize,
        aspect_ratio: this.aspectRatio,
        n: Number(this.imageCount) || 1
      }
      if (this.imageQualityOptions.length) {
        body.quality = this.imageQuality
      }
      return body
    },
    submit() {
      if (this.mode === 'image') {
        if (this.imageMode === 'reference') {
          this.generateImageEdit()
        } else {
          this.generateImage()
        }
      } else {
        this.generateVideo()
      }
    },
    async generateImage() {
      this.busy = true
      this.errorMessage = ''
      try {
        const result = await this.fetchWithTimeout('/v1/images/generations', {
          method: 'POST',
          headers: {
            'Authorization': 'Bearer ' + this.apiKey,
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(this.buildImageRequestBody())
        }, IMAGE_TIMEOUT_MS, '生图等待超过 10 分钟，请稍后重试')
        this.rawResponse = JSON.stringify(result, null, 2)
        this.setImageResults(result)
        this.loadBalance()
        this.loadHealth()
      } catch (e) {
        this.errorMessage = e.message || '生图失败，请稍后重试'
      } finally {
        this.busy = false
      }
    },
    async generateImageEdit() {
      if (!this.imageReferenceFiles.length) {
        this.errorMessage = '请先上传参考图'
        return
      }
      this.busy = true
      this.errorMessage = ''
      try {
        const form = new FormData()
        form.append('model', this.selectedImageModel)
        form.append('prompt', this.prompt.trim())
        form.append('response_format', 'b64_json')
        form.append('image_size', this.imageSize)
        form.append('aspect_ratio', this.aspectRatio)
        form.append('n', String(Number(this.imageCount) || 1))
        if (this.imageQualityOptions.length) {
          form.append('quality', this.imageQuality)
        }
        this.imageReferenceFiles.forEach(item => {
          form.append('image', item.file, item.name || 'reference.png')
        })
        const result = await this.fetchWithTimeout('/v1/image/edit', {
          method: 'POST',
          headers: {
            'Authorization': 'Bearer ' + this.apiKey
          },
          body: form
        }, IMAGE_TIMEOUT_MS, '参考图生图等待超过 10 分钟，请稍后重试')
        this.rawResponse = JSON.stringify(result, null, 2)
        this.setImageResults(result, 'reference')
        this.loadBalance()
        this.loadHealth()
      } catch (e) {
        this.errorMessage = e.message || '参考图生图失败，请稍后重试'
      } finally {
        this.busy = false
      }
    },
    async generateVideo() {
      if (this.needsVideoReference && !this.referenceFiles.length) {
        this.errorMessage = this.videoReferenceRequiredText
        return
      }
      if (this.videoMode === 'i2v' && this.referenceFiles.length !== 1) {
        this.errorMessage = '图生视频必须恰好上传 1 张参考图作为第一帧'
        return
      }
      this.busy = true
      this.errorMessage = ''
      this.activeVideoTaskId = ''
      const videoRunId = this.startVideoTaskTracking()
      try {
        const form = new FormData()
        form.append('model', this.selectedVideoModel)
        form.append('prompt', this.prompt.trim())
        form.append('seconds', String(this.normalizeVideoSeconds(this.videoSeconds)))
        form.append('aspect_ratio', this.videoAspectRatio)
        form.append('size', this.getVideoAspectRatioSize(this.videoAspectRatio, false))
        form.append('video_mode', this.videoMode)
        if (this.videoResolutionOptions.length) {
          form.append('resolution_name', this.videoResolution)
        }
        if (this.currentVideoSupportsPreset) {
          form.append('preset', this.videoPreset)
        }
        if (this.needsVideoReference && this.referenceFiles.length) {
          this.referenceFiles.forEach(item => {
            form.append('input_reference[]', item.file, item.name || 'reference.png')
          })
        }
        const created = await this.fetchWithTimeout('/v1/videos', {
          method: 'POST',
          headers: {
            'Authorization': 'Bearer ' + this.apiKey
          },
          body: form
        }, VIDEO_CREATE_TIMEOUT_MS, '视频任务创建请求超过 300 秒，请稍后重试', videoRunId)
        this.assertVideoTaskActive(videoRunId)
        const videoId = created && (created.id || created.task_id) ? String(created.id || created.task_id) : ''
        if (!videoId) {
          throw new Error('视频任务创建成功，但未返回 video_id')
        }
        this.activeVideoTaskId = videoId
        this.updateVideoTaskState(created, 'queued')
        this.rawResponse = JSON.stringify({ ...created, task_id: videoId }, null, 2)
        const finalStatus = await this.waitForVideoCompletion(videoId, videoRunId)
        this.updateVideoTaskState(finalStatus, 'completed')
        const result = {
          ...created,
          status: finalStatus.status || 'completed',
          final_status: finalStatus,
          content_url: `/v1/videos/${videoId}/content`,
          retrieve_url: `/v1/videos/${videoId}`
        }
        this.rawResponse = JSON.stringify(result, null, 2)
        await this.setVideoResult(result, videoRunId)
        this.assertVideoTaskActive(videoRunId)
        this.loadBalance()
        this.loadHealth()
      } catch (e) {
        if (!this.isVideoTaskCancellationError(e)) {
          const taskSuffix = this.activeVideoTaskId ? `（任务 ID：${this.activeVideoTaskId}）` : ''
          this.errorMessage = (e.message || '视频生成失败，请稍后重试') + taskSuffix
        }
      } finally {
        if (videoRunId === this.videoTaskRunId) {
          this.stopVideoTaskTracking()
          this.busy = false
        }
      }
    },
    startVideoTaskTracking() {
      this.cancelActiveVideoTask()
      this.videoTaskCancelled = false
      this.videoTaskStage = '正在提交视频任务'
      this.videoTaskStatus = 'submitting'
      this.videoTaskPhase = ''
      this.videoTaskProgress = null
      this.videoStartedAt = Date.now()
      this.videoElapsedSeconds = 0
      this.videoElapsedTimer = setInterval(() => {
        this.videoElapsedSeconds = Math.floor((Date.now() - this.videoStartedAt) / 1000)
      }, 1000)
      return this.videoTaskRunId
    },
    stopVideoTaskTracking() {
      if (this.videoElapsedTimer) {
        clearInterval(this.videoElapsedTimer)
        this.videoElapsedTimer = null
      }
    },
    cancelActiveVideoTask() {
      this.videoTaskCancelled = true
      this.videoTaskRunId += 1
      this.videoRequestControllers.forEach(controller => controller.abort())
      this.videoRequestControllers = []
      if (this.videoPollSleepTimer) {
        clearTimeout(this.videoPollSleepTimer)
        this.videoPollSleepTimer = null
      }
      if (this.videoPollSleepResolve) {
        const resolve = this.videoPollSleepResolve
        this.videoPollSleepResolve = null
        resolve()
      }
      this.stopVideoTaskTracking()
    },
    createVideoTaskCancellationError() {
      const error = new Error('视频任务轮询已取消')
      error.code = 'VIDEO_TASK_CANCELLED'
      return error
    },
    isVideoTaskCancellationError(error) {
      return !!(error && error.code === 'VIDEO_TASK_CANCELLED')
    },
    assertVideoTaskActive(videoRunId) {
      if (this.videoTaskCancelled || videoRunId !== this.videoTaskRunId) {
        throw this.createVideoTaskCancellationError()
      }
    },
    registerVideoRequestController(controller, videoRunId) {
      if (!controller || videoRunId === null || videoRunId === undefined) return
      this.assertVideoTaskActive(videoRunId)
      this.videoRequestControllers.push(controller)
    },
    unregisterVideoRequestController(controller) {
      if (!controller) return
      this.videoRequestControllers = this.videoRequestControllers.filter(item => item !== controller)
    },
    normalizeVideoProgress(progress) {
      if (progress === null || progress === undefined || progress === '') return null
      const parsed = Number.parseFloat(String(progress).replace('%', '').trim())
      if (!Number.isFinite(parsed)) return null
      return Math.min(100, Math.max(0, Math.round(parsed)))
    },
    updateVideoTaskState(status, fallbackStatus = '') {
      const normalizedStatus = String((status && status.status) || fallbackStatus || '').trim().toLowerCase()
      const normalizedPhase = String((status && status.phase) || '').trim().toLowerCase()
      this.videoTaskStatus = normalizedStatus || this.videoTaskStatus
      this.videoTaskPhase = normalizedPhase
      const progress = this.normalizeVideoProgress(status && status.progress)
      this.videoTaskProgress = progress

      if (VIDEO_COMPLETED_STATUSES.includes(normalizedStatus)) {
        this.videoTaskStage = '视频生成完成，正在加载结果'
      } else if (normalizedPhase === 'finalizing') {
        this.videoTaskStage = '视频已生成，正在准备视频文件'
      } else if (['in_progress', 'processing', 'running'].includes(normalizedStatus)) {
        this.videoTaskStage = '正在生成视频'
      } else if (['queued', 'pending', 'submitted', 'not_start'].includes(normalizedStatus)) {
        this.videoTaskStage = '视频任务已创建，正在排队'
      } else if (this.activeVideoTaskId) {
        this.videoTaskStage = '视频任务已创建，等待生成服务响应'
      }
    },
    async waitForVideoCompletion(videoId, videoRunId) {
      const deadline = Date.now() + this.videoPollTimeoutMs
      let lastStatus = null
      while (Date.now() < deadline) {
        const sleepMs = Math.min(VIDEO_POLL_INTERVAL_MS, Math.max(0, deadline - Date.now()))
        await this.sleep(sleepMs, videoRunId)
        this.assertVideoTaskActive(videoRunId)
        const remainingMs = deadline - Date.now()
        if (remainingMs <= 0) break
        const requestTimeoutMs = Math.min(VIDEO_CREATE_TIMEOUT_MS, remainingMs)
        const timeoutMessage = requestTimeoutMs < VIDEO_CREATE_TIMEOUT_MS
          ? '视频生成等待超过 10 分钟'
          : '视频状态查询请求超过 300 秒，请稍后重试'
        let status
        try {
          status = await this.fetchWithTimeout(`/v1/videos/${encodeURIComponent(videoId)}`, {
            method: 'GET',
            headers: {
              'Authorization': 'Bearer ' + this.apiKey
            }
          }, requestTimeoutMs, timeoutMessage, videoRunId)
        } catch (e) {
          if (this.isTransientVideoPollError(e) && Date.now() < deadline) {
            this.videoTaskStage = '任务生成中，正在查询进度'
            continue
          }
          throw e
        }
        this.assertVideoTaskActive(videoRunId)
        lastStatus = status
        const normalizedStatus = String((status && status.status) || '').toLowerCase()
        this.updateVideoTaskState(status)
        this.rawResponse = JSON.stringify({ ...status, task_id: videoId }, null, 2)
        if (VIDEO_COMPLETED_STATUSES.includes(normalizedStatus)) {
          return status
        }
        if (VIDEO_FAILED_STATUSES.includes(normalizedStatus)) {
          throw new Error(this.videoStatusErrorMessage(status))
        }
      }
      const suffix = lastStatus && lastStatus.status ? `，最后状态：${lastStatus.status}` : ''
      throw new Error(`视频生成等待超过 10 分钟${suffix}`)
    },
    videoStatusErrorMessage(status) {
      const error = status && status.error
      if (typeof error === 'string' && error) return error
      if (error && typeof error.message === 'string' && error.message) return error.message
      return '视频生成失败，请稍后重试'
    },
    sleep(ms, videoRunId) {
      return new Promise(resolve => {
        this.assertVideoTaskActive(videoRunId)
        this.videoPollSleepResolve = resolve
        this.videoPollSleepTimer = setTimeout(() => {
          this.videoPollSleepTimer = null
          this.videoPollSleepResolve = null
          resolve()
        }, ms)
      })
    },
    async refreshApiKeyForRetry() {
      await this.loadApiKey(true)
      return !!this.apiKey
    },
    async fetchWithTimeout(path, options, timeoutMs, timeoutMessage, videoRunId = null) {
      const controller = typeof AbortController !== 'undefined' ? new AbortController() : null
      const timeoutId = controller ? setTimeout(() => controller.abort(), timeoutMs) : null
      try {
        this.registerVideoRequestController(controller, videoRunId)
        const response = await fetch(this.runtimeRelayBase + path, {
          ...options,
          signal: controller ? controller.signal : undefined
        })
        if (!response.ok) {
          const text = await response.text()
          const error = new Error(this.parseErrorMessage(text, response.status))
          error.status = response.status
          throw error
        }
        const body = await response.json()
        if (videoRunId !== null && videoRunId !== undefined) this.assertVideoTaskActive(videoRunId)
        return body
      } catch (e) {
        if (e && e.name === 'AbortError') {
          if (videoRunId !== null && videoRunId !== undefined && (this.videoTaskCancelled || videoRunId !== this.videoTaskRunId)) {
            throw this.createVideoTaskCancellationError()
          }
          throw new Error(timeoutMessage)
        }
        throw e
      } finally {
        if (timeoutId) clearTimeout(timeoutId)
        this.unregisterVideoRequestController(controller)
      }
    },
    isTransientVideoPollError(error) {
      const status = Number(error && error.status)
      if ([408, 425, 429, 500, 502, 503, 504].includes(status)) return true
      const message = String((error && error.message) || '')
      return message.includes('渠道异常')
    },
    parseErrorMessage(text, status) {
      try {
        const parsed = JSON.parse(text)
        return (parsed.error && parsed.error.message) || parsed.message || parsed.detail || `请求失败 (${status})`
      } catch (e) {
        return `请求失败 (${status})`
      }
    },
    setImageResults(result, sourceMode = 'text') {
      const data = Array.isArray(result.data) ? result.data : []
      const rawResponse = JSON.stringify(result, null, 2)
      const nextResults = data.map((item, index) => {
        const mimeType = item.mime_type || 'image/png'
        const dataUrl = item.b64_json
          ? `data:${mimeType};base64,${item.b64_json}`
          : item.url
        const blob = dataUrl && String(dataUrl).indexOf('data:') === 0 ? dataUrlToBlob(dataUrl) : null
        const url = this.createAssetDisplayUrl(blob || dataUrl)
        const id = createMediaResultId()
        const extension = (mimeType.split('/')[1] || 'png').replace('jpeg', 'jpg')
        return {
          id,
          type: 'image',
          url,
          name: `media-image-${index + 1}.${extension}`,
          meta: `${this.selectedImageModel} · ${sourceMode === 'reference' ? '参考图' : '文生图'} · ${this.imageSize} · ${this.aspectRatio}`,
          assetKey: `${id}-asset`,
          assetValue: blob || dataUrl,
          rawResponse,
          createdAt: Date.now()
        }
      }).filter(item => item.url)
      if (!nextResults.length) {
        throw new Error('生图结果为空，请稍后重试')
      }
      this.results = this.limitDisplayedResults(nextResults.concat(this.results))
      nextResults.forEach(item => {
        saveMediaAsset(item.assetKey, item.assetValue || item.url, item.assetValue && item.assetValue.type ? item.assetValue.type : 'image').then(saved => {
          if (!saved) return
          saveMediaResult({
            id: item.id,
            type: item.type,
            assetKey: item.assetKey,
            name: item.name,
            meta: item.meta,
            model: this.selectedImageModel,
            prompt: this.prompt.trim(),
            rawResponse,
            createdAt: item.createdAt
          }, this.storageNamespace)
        })
      })
    },
    async setVideoResult(result, videoRunId) {
      this.assertVideoTaskActive(videoRunId)
      const contentUrl = result.content_url ? this.runtimeRelayBase + result.content_url : ''
      if (!contentUrl) {
        throw new Error('视频结果为空，请稍后重试')
      }
      const videoBlob = await this.fetchVideoBlob(contentUrl, VIDEO_DOWNLOAD_TIMEOUT_MS, true, videoRunId)
      this.assertVideoTaskActive(videoRunId)
      const objectUrl = URL.createObjectURL(videoBlob)
      this.objectUrls.push(objectUrl)
      const id = createMediaResultId()
      const rawResponse = JSON.stringify(result, null, 2)
      const item = {
        id,
        type: 'video',
        url: objectUrl,
        name: `media-video-${result.id || Date.now()}.mp4`,
        meta: `${this.selectedVideoModel} · ${this.videoSeconds} 秒 · ${this.videoAspectRatio}${this.videoResolutionOptions.length ? ' · ' + this.videoResolution : ''}`,
        sourceUrl: contentUrl,
        assetKey: `${id}-asset`,
        rawResponse,
        createdAt: Date.now()
      }
      this.results = this.limitDisplayedResults([item].concat(this.results))
      // 视频下载完成后立即展示；较大的 Blob 在后台写入 IndexedDB，避免缓存耗时阻塞结果页。
      saveMediaAsset(item.assetKey, videoBlob, videoBlob.type || 'video/mp4').then(saved => {
        if (!saved) return
        saveMediaResult({
          id: item.id,
          type: item.type,
          assetKey: item.assetKey,
          name: item.name,
          meta: item.meta,
          model: this.selectedVideoModel,
          prompt: this.prompt.trim(),
          rawResponse,
          createdAt: item.createdAt
        }, this.storageNamespace)
      })
    },
    limitDisplayedResults(items) {
      const next = items.slice(0, MAX_CACHED_RESULTS)
      const removed = items.slice(MAX_CACHED_RESULTS)
      const removedAssetKeys = []
      removed.forEach(item => {
        if (item.url && item.url.startsWith('blob:')) {
          URL.revokeObjectURL(item.url)
          this.objectUrls = this.objectUrls.filter(url => url !== item.url)
        }
        if (item.assetKey) {
          removedAssetKeys.push(item.assetKey)
        }
      })
      if (removedAssetKeys.length) {
        removeMediaResults(removedAssetKeys, this.storageNamespace)
      }
      return next
    },
    async fetchVideoBlob(url, timeoutMs, allowAuthRetry = true, videoRunId = null) {
      const controller = typeof AbortController !== 'undefined' ? new AbortController() : null
      const timeoutId = controller ? setTimeout(() => controller.abort(), timeoutMs) : null
      try {
        this.registerVideoRequestController(controller, videoRunId)
        const response = await fetch(url, {
          headers: { 'Authorization': 'Bearer ' + this.apiKey },
          signal: controller ? controller.signal : undefined
        })
        if (!response.ok) {
          if (response.status === 401 && allowAuthRetry) {
            const refreshed = await this.refreshApiKeyForRetry()
            if (refreshed) {
              return await this.fetchVideoBlob(url, timeoutMs, false, videoRunId)
            }
          }
          throw new Error('视频内容获取失败，请稍后重试')
        }
        const blob = await response.blob()
        if (videoRunId !== null && videoRunId !== undefined) this.assertVideoTaskActive(videoRunId)
        return blob
      } catch (e) {
        if (e && e.name === 'AbortError') {
          if (videoRunId !== null && videoRunId !== undefined && (this.videoTaskCancelled || videoRunId !== this.videoTaskRunId)) {
            throw this.createVideoTaskCancellationError()
          }
          throw new Error('视频内容获取超过 10 分钟，请稍后重试')
        }
        throw e
      } finally {
        if (timeoutId) clearTimeout(timeoutId)
        this.unregisterVideoRequestController(controller)
      }
    },
    revokeResultObjectUrls() {
      this.results.forEach(item => {
        if (item.url && item.url.startsWith('blob:')) {
          URL.revokeObjectURL(item.url)
          this.objectUrls = this.objectUrls.filter(url => url !== item.url)
        }
      })
    },
    revokeObjectUrls() {
      this.objectUrls.forEach(url => URL.revokeObjectURL(url))
      this.objectUrls = []
    },
    clearResults() {
      this.revokeResultObjectUrls()
      this.results = []
      this.rawResponse = ''
      this.errorMessage = ''
      clearMediaResults(this.storageNamespace)
    },
    createAssetDisplayUrl(value) {
      if (!value) return ''
      if (typeof Blob !== 'undefined' && value instanceof Blob) {
        const url = URL.createObjectURL(value)
        this.objectUrls.push(url)
        return url
      }
      const raw = String(value)
      if (raw.indexOf('data:') === 0) {
        const blob = dataUrlToBlob(raw)
        if (blob) {
          const url = URL.createObjectURL(blob)
          this.objectUrls.push(url)
          return url
        }
      }
      return raw
    },
    previewImage(item) {
      this.previewImageUrl = item && item.url ? item.url : ''
      this.previewVisible = !!this.previewImageUrl
    },
    previewReference(item) {
      this.previewImageUrl = item && item.url ? item.url : ''
      this.previewVisible = !!this.previewImageUrl
    },
    openExternalUrl(url) {
      if (!url) return
      const opened = window.open(url, '_blank', 'noopener,noreferrer')
      if (opened) return
      const link = document.createElement('a')
      link.href = url
      link.target = '_blank'
      link.rel = 'noopener noreferrer'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
    },
    openItem(item) {
      if (!item || !item.url) return
      if (item.type === 'image') {
        this.previewImage(item)
        return
      }
      this.openExternalUrl(item.url)
    },
    downloadItem(item) {
      if (!item || !item.url) return
      let href = item.url
      let revoke = false
      if (String(href).indexOf('data:') === 0) {
        const blob = dataUrlToBlob(href)
        if (!blob) return
        href = URL.createObjectURL(blob)
        revoke = true
      }
      const link = document.createElement('a')
      link.href = href
      link.download = item.name || (item.type === 'video' ? 'media-video.mp4' : 'media-image.png')
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      if (revoke) {
        setTimeout(function () {
          URL.revokeObjectURL(href)
        }, 1000)
      }
    },
    getAspectRatioMeta(ratio) {
      const value = String(ratio || '').trim()
      if (!value || value === 'auto') {
        return { icon: 'sync', short: '自动', label: 'auto（自动）' }
      }
      const parts = value.split(':')
      if (parts.length !== 2) {
        return { icon: 'fullscreen', short: value, label: value }
      }
      const width = Number(parts[0])
      const height = Number(parts[1])
      if (!Number.isFinite(width) || !Number.isFinite(height) || width <= 0 || height <= 0) {
        return { icon: 'fullscreen', short: value, label: value }
      }
      if (width === height) {
        return { icon: 'border', short: '方图', label: `${value}（方图）` }
      }
      if (width > height) {
        return { icon: 'desktop', short: '横图', label: `${value}（横图）` }
      }
      return { icon: 'mobile', short: '竖图', label: `${value}（竖图）` }
    },
    getImageAspectRatioIcon(ratio) {
      return this.getAspectRatioMeta(ratio).icon
    },
    getImageAspectRatioShort(ratio) {
      return this.getAspectRatioMeta(ratio).short
    },
    getImageAspectRatioLabel(ratio) {
      return this.getAspectRatioMeta(ratio).label
    },
    getVideoAspectRatioSize(ratio, display = true) {
      const value = VIDEO_ASPECT_RATIO_SIZE_MAP[ratio] || '1280×720'
      return display ? value : value.replace('×', 'x')
    },
    getVideoAspectRatioLabel(ratio) {
      return `${ratio}（${this.getVideoAspectRatioSize(ratio)}）`
    },
    getVideoAspectRatioIcon(ratio) {
      return this.getVideoSizeIcon(this.getVideoAspectRatioSize(ratio, false))
    },
    getVideoSizeMeta(size) {
      const match = String(size || '').match(/^(\d+)x(\d+)$/i)
      if (!match) {
        return { orientation: 'custom', label: String(size || ''), icon: 'fullscreen', ratio: '' }
      }
      const width = Number(match[1])
      const height = Number(match[2])
      if (width > height) {
        return { orientation: 'landscape', label: `横屏 ${width}×${height}`, icon: 'desktop', ratio: `${width}:${height}` }
      }
      if (height > width) {
        return { orientation: 'portrait', label: `竖屏 ${width}×${height}`, icon: 'mobile', ratio: `${width}:${height}` }
      }
      return { orientation: 'square', label: `方形 ${width}×${height}`, icon: 'border', ratio: '1:1' }
    },
    getVideoSizeLabel(size) {
      return this.getVideoSizeMeta(size).label
    },
    getVideoSizeIcon(size) {
      return this.getVideoSizeMeta(size).icon
    },
    getVideoSizeRatio(size) {
      return this.getVideoSizeMeta(size).ratio
    }
  }
}
</script>

<style lang="less" scoped>
.media-workbench {
  padding: 0 0 16px;
  background: transparent;
  color: var(--ios-label-primary, #1c1c1e);
  font-family: var(--ios-font-sans);
  -webkit-font-smoothing: antialiased;
  overflow-x: hidden;
}

/* 顶部标题与状态药丸条 */
.media-topbar {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px 20px;
  margin-bottom: 16px;

  > div:first-child {
    min-width: 0;
    flex: 1 1 240px;
  }

  h1 {
    margin: 0;
    font-size: 22px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    letter-spacing: -0.025em;
    line-height: 1.25;
  }

  p {
    margin: 4px 0 0;
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 13px;
    line-height: 1.45;
  }
}

.media-status-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.media-status-card {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 6px 12px;
  background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  border-radius: 999px;
  box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
  white-space: nowrap;
  transition: background-color 0.16s ease, border-color 0.16s ease;

  &:hover {
    background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
  }

  strong {
    color: var(--ios-label-primary, #1c1c1e);
    font-size: 13px;
    font-weight: 600;
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
  }

  small {
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 11.5px;
    font-variant-numeric: tabular-nums;
  }
}

.status-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  display: inline-block;
  flex-shrink: 0;
}

.dot-good {
  background-color: var(--ios-green-dot, #34c759);
  box-shadow: 0 0 0 3px var(--ios-green-tint, rgba(52, 199, 89, 0.12));
}

.dot-warning {
  background-color: var(--ios-orange-dot, #ff9500);
  box-shadow: 0 0 0 3px var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
}

.dot-bad {
  background-color: var(--ios-red-dot, #ff3b30);
  box-shadow: 0 0 0 3px var(--ios-red-tint, rgba(255, 59, 48, 0.11));
}

.dot-unknown {
  background-color: var(--ios-label-quaternary, #8e8e93);
}

.dot-credit {
  background-color: var(--ios-indigo, #5856d6);
  box-shadow: 0 0 0 3px var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
}

.status-name {
  color: var(--ios-label-secondary, #48484a);
  font-size: 12px;
  font-weight: 500;
}

/* 主双栏布局：控制面板 + 结果画布 */
.media-layout {
  display: grid;
  grid-template-columns: minmax(0, 368px) minmax(0, 1fr);
  gap: 16px;
  align-items: start;
}

.media-controls,
.media-results {
  min-width: 0;
  background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  border-radius: 18px;
  box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
}

.media-controls {
  position: sticky;
  top: 12px;
  padding: 18px 20px;
}

.media-results {
  min-height: 600px;
  padding: 20px;
}

/* 原生 iOS 分段控制器 */
.mode-switch,
.image-mode-switch,
.video-mode-switch {
  display: flex;
  width: 100%;
  margin-bottom: 18px;

  &.ant-radio-group-solid {
    background-color: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border-radius: 11px;
    padding: 3px;
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.08));
    display: flex;
  }

  /deep/ .ant-radio-button-wrapper {
    flex: 1 1 0;
    min-width: 0;
    text-align: center;
    background: transparent;
    border: none;
    border-radius: 8px !important;
    color: var(--ios-label-secondary, #48484a);
    font-size: 12.5px;
    font-weight: 500;
    height: 32px;
    line-height: 32px;
    padding: 0 6px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    box-shadow: none !important;
    transition: background-color 0.16s ease, color 0.16s ease, box-shadow 0.16s ease;

    &:not(:first-child)::before {
      display: none;
    }

    &:hover:not(.ant-radio-button-wrapper-disabled):not(.ant-radio-button-wrapper-checked) {
      color: var(--ios-label-primary, #1c1c1e);
      background: rgba(255, 255, 255, 0.45);
    }
  }

  /deep/ .ant-radio-button-wrapper-checked:not(.ant-radio-button-wrapper-disabled) {
    background: var(--ios-card-solid, #ffffff);
    color: var(--ios-label-primary, #1c1c1e);
    box-shadow: var(--ios-shadow-thumb) !important;
    font-weight: 600;
  }

  /deep/ .ant-radio-button-wrapper-disabled {
    color: var(--ios-label-quaternary, #8e8e93);
    background: transparent;
    opacity: 0.65;
  }
}

.image-mode-switch,
.video-mode-switch {
  margin-bottom: 0;
}

/* 表单字段 */
.field-block {
  margin-bottom: 16px;
  position: relative;

  label {
    display: block;
    margin-bottom: 6px;
    color: var(--ios-label-secondary, #48484a);
    font-size: 12.5px;
    font-weight: 600;
  }

  /deep/ .ant-select {
    width: 100%;
  }

  /deep/ .ant-select-selection {
    background-color: rgba(255, 255, 255, 0.88);
    border: 0.5px solid var(--ios-hairline-strong, rgba(60, 60, 67, 0.16));
    border-radius: 10px !important;
    height: 36px;
    transition: border-color 0.16s ease, box-shadow 0.16s ease, background-color 0.16s ease;
  }

  /deep/ .ant-select-selection__rendered {
    line-height: 34px;
    margin-left: 11px;
    margin-right: 28px;
  }

  /deep/ .ant-input-number {
    width: 100%;
    height: 36px;
    overflow: hidden;
    border: 0.5px solid var(--ios-hairline-strong, rgba(60, 60, 67, 0.16));
    border-radius: 10px !important;
    background-color: rgba(255, 255, 255, 0.88);
    transition: border-color 0.16s ease, box-shadow 0.16s ease, background-color 0.16s ease;
  }

  /deep/ .ant-input-number-input {
    height: 34px;
    color: var(--ios-label-primary, #1c1c1e);
  }

  /deep/ .ant-input-number-focused,
  /deep/ .ant-input-number:focus,
  /deep/ .ant-select-open .ant-select-selection,
  /deep/ .ant-select-focused .ant-select-selection {
    border-color: var(--ios-blue, #007aff);
    box-shadow: 0 0 0 3px var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    background-color: #ffffff;
  }

  /deep/ .video-size-dropdown {
    max-width: 100%;
    min-width: 100% !important;
  }
}

.field-hint {
  margin-top: 6px;
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 11.5px;
  line-height: 1.45;
}

.field-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

/* 时长滑块 */
.duration-label-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 4px;

  label {
    margin-bottom: 0;
  }
}

.duration-current {
  color: var(--ios-blue, #007aff);
  font-size: 13px;
  font-weight: 600;
  font-family: var(--ios-font-mono);
  font-variant-numeric: tabular-nums;
}

.duration-slider {
  margin: 6px 8px 18px;

  /deep/ .ant-slider-rail {
    background-color: rgba(118, 118, 128, 0.18);
    height: 4px;
    border-radius: 999px;
  }

  /deep/ .ant-slider-track {
    background-color: var(--ios-blue, #007aff);
    height: 4px;
    border-radius: 999px;
  }

  /deep/ .ant-slider-handle {
    width: 16px;
    height: 16px;
    margin-top: -6px;
    border: 2px solid var(--ios-blue, #007aff);
    background: #ffffff;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.14);

    &:focus,
    &.ant-tooltip-open {
      border-color: var(--ios-blue-hover, #0066d6);
      box-shadow: 0 0 0 4px var(--ios-blue-tint, rgba(0, 122, 255, 0.16));
    }
  }

  /deep/ .ant-slider-dot-active {
    border-color: var(--ios-blue, #007aff);
  }

  /deep/ .ant-slider-mark-text {
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 11px;
    font-variant-numeric: tabular-nums;
  }

  /deep/ .ant-slider-disabled .ant-slider-track {
    background-color: rgba(142, 142, 147, 0.45);
  }
}

.video-size-option {
  display: flex;
  min-width: 0;
  width: 100%;
  align-items: center;
  gap: 8px;
  white-space: nowrap;

  /deep/ .anticon {
    flex: 0 0 auto;
    color: var(--ios-blue, #007aff);
  }
}

.video-size-option-main {
  color: var(--ios-label-primary, #1c1c1e);
  font-weight: 500;
}

.video-size-option-ratio {
  margin-left: auto;
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 11.5px;
  font-variant-numeric: tabular-nums;
}

/* 提示词输入容器 */
.prompt-input-wrapper {
  border: 0.5px solid var(--ios-hairline-strong, rgba(60, 60, 67, 0.16));
  border-radius: 12px;
  background-color: rgba(255, 255, 255, 0.88);
  transition: border-color 0.16s ease, box-shadow 0.16s ease, background-color 0.16s ease;
  overflow: hidden;

  &:focus-within {
    background-color: #ffffff;
    border-color: var(--ios-blue, #007aff);
    box-shadow: 0 0 0 3px var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
  }

  /deep/ .ant-input {
    border: none !important;
    background-color: transparent !important;
    box-shadow: none !important;
    padding: 10px 12px 6px;
    font-size: 13.5px;
    line-height: 1.5;
    resize: none;
    font-family: inherit;
    color: var(--ios-label-primary, #1c1c1e);

    &::placeholder {
      color: var(--ios-label-quaternary, #8e8e93);
    }
  }
}

.prompt-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 12px 8px;
  border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.09));
  background-color: rgba(118, 118, 128, 0.045);
}

.prompt-char-count {
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 11px;
  font-variant-numeric: tabular-nums;
}

.btn-clear-prompt {
  background: transparent;
  border: none;
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 11.5px;
  cursor: pointer;
  padding: 2px 4px;
  border-radius: 6px;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  transition: color 0.15s ease, background-color 0.15s ease;

  &:hover {
    color: var(--ios-red, #d70015);
    background: var(--ios-red-tint, rgba(255, 59, 48, 0.09));
  }
}

/* 参考图上传区 */
.reference-panel {
  margin-bottom: 16px;

  /deep/ .ant-btn {
    margin-top: 10px;
    width: 100%;
    border-radius: 10px;
    background-color: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border: none;
    box-shadow: none;
    color: var(--ios-label-secondary, #48484a);
    font-size: 12.5px;
    font-weight: 500;
    height: 34px;
    transition: background-color 0.16s ease, color 0.16s ease;

    &:hover {
      background-color: rgba(118, 118, 128, 0.16);
      color: var(--ios-label-primary, #1c1c1e);
    }
  }
}

.reference-required {
  margin-top: 8px;
  padding: 7px 10px;
  border-radius: 10px;
  background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
  color: var(--ios-orange, #c96a00);
  font-size: 11.5px;
  line-height: 1.45;
}

.hidden-input {
  display: none;
}

.reference-drop {
  width: 100%;
  min-height: 86px;
  padding: 14px 12px;
  border: 1px dashed var(--ios-hairline-strong, rgba(60, 60, 67, 0.22));
  border-radius: 12px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.07));
  color: var(--ios-label-secondary, #48484a);
  cursor: pointer;
  transition: background-color 0.16s ease, border-color 0.16s ease, color 0.16s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  font-size: 12.5px;
  font-weight: 500;
  line-height: 1.4;

  &:hover {
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.09));
    border-color: var(--ios-blue, #007aff);
    color: var(--ios-blue, #007aff);
  }
}

.reference-thumb-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
  margin-top: 10px;
}

.reference-thumb {
  position: relative;
  width: 100%;
  aspect-ratio: 1;
  overflow: hidden;
  border-radius: 10px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  cursor: zoom-in;

  img {
    display: block;
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.18s ease;
  }

  &:hover img {
    transform: scale(1.04);
  }
}

.reference-remove {
  position: absolute;
  top: 4px;
  right: 4px;
  width: 22px;
  height: 22px;
  padding: 0;
  border: 0;
  border-radius: 50%;
  background: rgba(28, 28, 30, 0.68);
  color: #ffffff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 10px;
  transition: background-color 0.15s ease;

  &:hover {
    background: rgba(28, 28, 30, 0.90);
  }
}

/* 底部提交操作区：纵向舒展排列，杜绝侧栏挤压 */
.action-row {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));

  /deep/ .ant-btn {
    width: 100%;
    border-radius: 11px;
    font-weight: 600;
    transition: background-color 0.16s ease, border-color 0.16s ease, opacity 0.16s ease, transform 0.12s ease;
  }

  /deep/ .ant-btn-primary {
    height: 42px;
    font-size: 14.5px;
    background-color: var(--ios-blue, #007aff);
    border-color: var(--ios-blue, #007aff);
    color: #ffffff;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.24), 0 6px 14px -6px rgba(0, 122, 255, 0.5);

    &:hover:not([disabled]),
    &:focus:not([disabled]) {
      background-color: var(--ios-blue-hover, #0066d6);
      border-color: var(--ios-blue-hover, #0066d6);
    }

    &[disabled] {
      background-color: var(--ios-recessed-bg, rgba(118, 118, 128, 0.14));
      border-color: transparent;
      color: var(--ios-label-quaternary, #8e8e93);
      box-shadow: none;
    }
  }

  /deep/ .ant-btn:not(.ant-btn-primary) {
    height: 36px;
    font-size: 13px;
    font-weight: 500;
    background-color: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border-color: transparent;
    box-shadow: none;
    color: var(--ios-label-secondary, #48484a);

    &:hover:not([disabled]),
    &:focus:not([disabled]) {
      background-color: rgba(118, 118, 128, 0.16);
      color: var(--ios-label-primary, #1c1c1e);
    }

    &[disabled] {
      background-color: rgba(118, 118, 128, 0.05);
      color: var(--ios-label-quaternary, #8e8e93);
    }
  }
}

.action-submit {
  display: flex;
  flex-direction: column;
  width: 100%;
  min-width: 0;
  align-items: stretch;
  gap: 8px;
}

.credit-estimate {
  align-self: center;
  display: inline-flex;
  align-items: center;
  padding: 3px 10px;
  border-radius: 999px;
  background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.10));
  color: var(--ios-indigo, #5856d6);
  font-size: 12px;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

/* 错误提示圆角融合 */
.media-controls /deep/ .ant-alert {
  margin-top: 4px;
  border-radius: 12px;
  font-size: 12.5px;
}

/* 右侧结果展示区 */
.result-empty {
  display: flex;
  min-height: 520px;
  align-items: center;
  justify-content: center;
  flex-direction: column;
  color: var(--ios-label-tertiary, #6e6e73);
  text-align: center;
  padding: 24px 16px;

  /deep/ .anticon {
    margin-bottom: 12px;
    font-size: 40px;
    color: var(--ios-label-quaternary, #8e8e93);
    opacity: 0.72;
  }

  h3 {
    margin: 0 0 6px;
    color: var(--ios-label-primary, #1c1c1e);
    font-size: 16px;
    font-weight: 600;
  }

  p {
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 13px;
    max-width: 280px;
    margin: 0;
    line-height: 1.5;
  }
}

.busy-box {
  gap: 14px;
}

.video-task-live {
  width: 100%;
  max-width: 380px;
  padding: 14px 16px;
  border: 0.5px solid rgba(0, 122, 255, 0.16);
  border-radius: 14px;
  background: rgba(0, 122, 255, 0.055);
  text-align: left;

  /deep/ .ant-progress-bg {
    background-color: var(--ios-blue, #007aff);
  }

  /deep/ .ant-progress + .video-task-meta {
    margin-top: 8px;
  }
}

.video-task-meta {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 6px 12px;
  color: var(--ios-label-secondary, #48484a);
  font-size: 12px;
  font-variant-numeric: tabular-nums;
}

.video-task-id {
  display: block;
  overflow-wrap: anywhere;
  margin-top: 8px;
  color: var(--ios-label-tertiary, #6e6e73);
  font-family: var(--ios-font-mono);
  font-size: 11px;
  line-height: 1.5;
}

.result-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 16px;
}

.video-grid {
  grid-template-columns: minmax(0, 720px);
}

.result-card {
  position: relative;
  overflow: hidden;
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.90);
  box-shadow: 0 4px 14px -8px rgba(15, 23, 42, 0.12), var(--ios-specular-top);
  transition: transform 0.18s ease, box-shadow 0.18s ease;
  display: flex;
  flex-direction: column;
  min-width: 0;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 24px -12px rgba(15, 23, 42, 0.18), var(--ios-specular-top);

    .image-preview-btn img {
      transform: scale(1.02);
    }

    .media-hover-overlay {
      opacity: 1;
      pointer-events: auto;
    }

    .overlay-actions {
      transform: translateY(0);
    }
  }
}

.result-media-wrapper {
  position: relative;
  width: 100%;
  overflow: hidden;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.08));
}

.image-preview-btn {
  display: block;
  width: 100%;
  aspect-ratio: 1;
  padding: 0;
  border: 0;
  background: transparent;
  cursor: zoom-in;
  overflow: hidden;

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    transition: transform 0.2s ease;
  }
}

.media-hover-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(28, 28, 30, 0.34);
  opacity: 0;
  transition: opacity 0.18s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  pointer-events: none;
}

.overlay-actions {
  display: flex;
  gap: 10px;
  transform: translateY(6px);
  transition: transform 0.18s ease;
}

.action-icon-btn {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.94);
  border: 0.5px solid rgba(255, 255, 255, 0.95);
  color: var(--ios-label-primary, #1c1c1e);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.16);
  transition: background-color 0.15s ease, color 0.15s ease, transform 0.12s ease;
  font-size: 15px;

  &:hover {
    background: #ffffff;
    transform: scale(1.06);
    color: var(--ios-blue, #007aff);
  }
}

.video-preview {
  width: 100%;
  aspect-ratio: 16 / 9;
  background: #1c1c1e;
  display: block;
}

.result-meta {
  padding: 12px 13px;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.meta-info {
  min-width: 0;

  strong {
    display: block;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    color: var(--ios-label-primary, #1c1c1e);
    font-size: 13px;
    font-weight: 600;
  }

  span {
    display: block;
    margin-top: 2px;
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 11.5px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
}

.video-actions {
  display: flex;
  gap: 8px;
  margin-top: 10px;
  border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  padding-top: 10px;
}

.action-btn-mini {
  flex: 1;
  height: 32px;
  font-size: 12px;
  font-weight: 500;
  border-radius: 9px;
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.12));
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.08));
  color: var(--ios-label-primary, #1c1c1e);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;

  &:hover {
    border-color: rgba(0, 122, 255, 0.3);
    color: var(--ios-blue, #007aff);
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
  }
}

/* 原始响应折叠栏 */
.raw-collapse {
  margin-top: 18px;
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.07));
  border-radius: 12px;
  overflow: hidden;

  /deep/ .ant-collapse-item {
    border-bottom: none;
  }

  /deep/ .ant-collapse-header {
    font-weight: 500;
    color: var(--ios-label-secondary, #48484a);
    font-size: 12.5px;
    padding: 10px 14px 10px 36px;
  }

  /deep/ .ant-collapse-content {
    border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    background: transparent;
  }

  pre {
    max-height: 220px;
    max-width: 100%;
    overflow: auto;
    margin: 0;
    font-family: var(--ios-font-mono);
    font-size: 11.5px;
    line-height: 1.5;
    background: rgba(255, 255, 255, 0.86);
    padding: 12px;
    border-radius: 9px;
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.08));
    color: var(--ios-label-secondary, #48484a);
  }
}

.preview-modal-image {
  display: block;
  max-width: 100%;
  max-height: 72vh;
  margin: 0 auto;
  border-radius: 10px;
  object-fit: contain;
}

/* 平板与中等宽度（<= 1024px）：切换为单列堆叠 */
@media (max-width: 1024px) {
  .media-layout {
    grid-template-columns: minmax(0, 1fr);
  }

  .media-controls {
    position: static;
  }

  .media-results {
    min-height: 360px;
  }

  .result-empty {
    min-height: 300px;
  }
}

/* 手机端（<= 768px）：全宽触控友好 + 零 hover 死角 */
@media (max-width: 768px) {
  .media-topbar {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
    margin-bottom: 14px;

    h1 {
      font-size: 20px;
    }

    p {
      font-size: 12.5px;
    }
  }

  .media-status-row {
    gap: 7px;
  }

  .media-status-card {
    padding: 5px 10px;
    font-size: 12px;

    strong {
      font-size: 12.5px;
    }
  }

  .media-layout {
    gap: 14px;
  }

  .media-controls,
  .media-results {
    padding: 14px;
    border-radius: 16px;
  }

  .media-results {
    min-height: 280px;
  }

  .mode-switch,
  .image-mode-switch,
  .video-mode-switch {
    /deep/ .ant-radio-button-wrapper {
      height: 36px;
      line-height: 36px;
      font-size: 12.5px;
      padding: 0 5px;
    }
  }

  .duration-slider {
    margin: 10px 10px 20px;

    /deep/ .ant-slider-handle {
      width: 20px;
      height: 20px;
      margin-top: -8px;
    }
  }

  .reference-thumb-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .reference-remove {
    width: 24px;
    height: 24px;
    font-size: 11px;
  }

  .result-empty {
    min-height: 240px;
    padding: 20px 12px;
  }

  .result-grid,
  .video-grid {
    grid-template-columns: minmax(0, 1fr);
    gap: 14px;
  }

  .result-card:hover {
    transform: none;
  }

  /* 手机端无 hover：图片右下角常驻轻量圆形预览/下载按钮 */
  .media-hover-overlay {
    opacity: 1;
    background: transparent;
    align-items: flex-end;
    justify-content: flex-end;
    padding: 10px;
    pointer-events: none;
  }

  .overlay-actions {
    transform: none;
    gap: 8px;
    pointer-events: auto;
  }

  .action-icon-btn {
    width: 34px;
    height: 34px;
    font-size: 14px;
    background: rgba(255, 255, 255, 0.92);
  }

  .action-btn-mini {
    height: 36px;
    font-size: 12.5px;
  }
}

/* 窄屏手机（<= 480px） */
@media (max-width: 480px) {
  .media-status-card {
    padding: 5px 9px;
    gap: 5px;

    .status-name {
      font-size: 11.5px;
    }

    strong {
      font-size: 12px;
    }

    small {
      font-size: 10.5px;
    }
  }

  .mode-switch,
  .image-mode-switch,
  .video-mode-switch {
    /deep/ .ant-radio-button-wrapper {
      font-size: 12px;
      padding: 0 3px;
    }
  }

  .field-grid {
    gap: 10px;
  }

  .reference-drop {
    min-height: 76px;
    font-size: 12px;
  }
}

@media (max-width: 340px) {
  .field-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .reference-thumb-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>

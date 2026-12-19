<template>
  <div class="chat-group">
    <span class="group-label">分组</span>
    <a-select
      class="group-select"
      aria-label="选择模型分组"
      :value="value || undefined"
      :placeholder="loading ? '加载中…' : (groups.length ? '请选择分组' : '暂无可用分组')"
      :loading="loading"
      :disabled="disabled || loading || !groups.length"
      :dropdownMatchSelectWidth="false"
      @change="$emit('change', $event)"
    >
      <a-select-option v-for="group in groups" :key="group.id" :value="group.id">
        {{ group.name }}{{ group.is_default ? '（默认）' : '' }}{{ showMultiplier ? ' · ' + group.multiplier + '×' : '' }}
      </a-select-option>
    </a-select>
    <a-tooltip title="刷新模型和分组">
      <a-button type="link" icon="reload" aria-label="刷新模型和分组" :disabled="loading || disabled" @click="$emit('refresh')" />
    </a-tooltip>
  </div>
</template>

<script>
export default {
  name: 'ChatGroupSelector',
  props: {
    groups: { type: Array, required: true },
    value: Number,
    showMultiplier: Boolean,
    loading: Boolean,
    disabled: Boolean
  }
}
</script>

<style scoped>
.chat-group {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
}
.group-label { font-size: 13px; color: #596578; flex-shrink: 0; }
.group-select { width: 210px; min-width: 120px; }
.chat-group button { padding: 0; }
@media (max-width: 767px) {
  .chat-group { padding: 7px 14px; background: #fff; }
  .group-select { flex: 1; }
}
</style>

// A saved group that disappeared must never silently become a different paid route.
export function selectChatGroup(groups, savedId) {
  return savedId == null
    ? groups.find(group => group.is_default)
    : groups.find(group => group.id === savedId)
}

export function siteChatUrl(groupId, endpoint) {
  if (!Number.isSafeInteger(groupId) || groupId <= 0) throw new Error('请先选择分组')
  return (process.env.VUE_APP_BASE_API || '') + '/api/user/chat/' + groupId + '/' + endpoint
}

// Only use the task identifier from a cached URL. A site token belongs on our API origin.
export function siteVideoUrl(url) {
  const match = String(url).match(/\/(?:v1|api\/user\/chat)\/videos\/([^/?#]+)\/content(?:[?#].*)?$/)
  if (!match || !/^[a-zA-Z0-9_.:-]+$/.test(match[1]) || ['.', '..'].includes(match[1])) return ''
  return (process.env.VUE_APP_BASE_API || '') + '/api/user/chat/videos/' + match[1] + '/content'
}

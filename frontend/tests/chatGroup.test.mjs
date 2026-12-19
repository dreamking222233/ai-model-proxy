import { test } from 'node:test'
import assert from 'node:assert/strict'
import { selectChatGroup, siteChatUrl, siteVideoUrl } from '../src/utils/chatGroup.js'

const groups = [{ id: 12, is_default: false }, { id: 11, is_default: true }]
const base = process.env.VUE_APP_BASE_API || ''

test('new chat uses only an available default, otherwise requires explicit choice', () => {
  assert.equal(selectChatGroup(groups).id, 11)
  assert.equal(selectChatGroup(groups.slice(0, 1)), undefined)
  assert.equal(selectChatGroup([]), undefined)
})

test('restore the saved group or block without falling back', () => {
  assert.equal(selectChatGroup(groups, 12).id, 12)
  assert.equal(selectChatGroup(groups, 13), undefined)
})

test('route each protocol to the selected group, reject malformed group IDs', () => {
  for (const path of ['messages', 'completions', 'images/generations', 'images/edits', 'created/video']) {
    assert.equal(siteChatUrl(12, path), base + '/api/user/chat/12/' + path)
  }
  for (const id of [null, 0, -1, '12/other', 1.5]) assert.throws(() => siteChatUrl(id, 'messages'))
})

test('cached video content uses the site API origin and only the task ID', () => {
  assert.equal(siteVideoUrl('https://old.invalid/v1/videos/task-12/content'), base + '/api/user/chat/videos/task-12/content')
  assert.equal(siteVideoUrl('/v1/videos/../content'), '')
  assert.equal(siteVideoUrl('https://other.invalid/video.mp4'), '')
})

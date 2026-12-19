<template>
  <div class="quick-start-page">
    <div class="page-container">
      <!-- Hero Section -->
      <section class="hero-section">
        <div class="hero-glass">
          <h1 class="hero-title">快速开始指南</h1>
          <p class="hero-desc">只需 4 个简单环节，助您在任何现代 AI 开发环境（OpenAI / Anthropic 兼容协议）中快速起飞。</p>
        </div>
      </section>

      <div class="content-layout">
        <main class="quickstart-main">

      <!-- Step 1: Authentication -->
      <section class="step-section" id="section-key">
        <div class="section-card-glass">
          <div class="section-badge">01</div>
          <div class="section-content">
            <h2 class="section-title">获取认证凭据</h2>
            <p>在您的 <a @click="$router.push('/user/api-keys')" class="animated-link">密钥管理</a> 页面创建专属 API Key。请确保它已启用且余额充足。</p>
            
            <a-alert
              type="info"
              show-icon
              message="安全加固"
              description="平台采用动态转发机制，支持 OpenAI 与 Anthropic 两类标准化 Header 认证。"
              class="custom-alert"
            />

            <div class="config-display">
              <div class="config-row">
                <div class="config-label">
                  <a-icon type="global" /> API Base
                </div>
                <div class="config-value-group">
                  <div class="config-code"><code>{{ relayBase }}</code></div>
                  <a-button type="link" size="small" class="copy-btn-mini" @click="handleCopy(relayBase, 'base')">
                    <a-icon :type="copyStates['base'] ? 'check' : 'copy'" :class="{ 'success-icon': copyStates['base'] }" />
                  </a-button>
                </div>
              </div>
              <div class="config-row">
                <div class="config-label">
                  <a-icon type="lock" /> 认证方式
                </div>
                <div class="config-value-group">
                  <div class="config-code"><code>Authorization: Bearer sk-xxxx</code></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Step 2: Tool Configuration -->
      <section class="step-section" id="section-config" data-tour="quickstart-tools">
        <div class="section-card-glass">
          <div class="section-badge">02</div>
          <div class="section-content">
            <h2 class="section-title">配置开发工具</h2>
            <p>本平台原生兼容各类顶级开源 AI 框架。选择您的常用工具，获取即插即用的配置代码。</p>

            <div id="tour-quickstart-tools">
            <a-tabs v-model="activeTab" class="modern-tabs">
              <!-- Claude Code -->
              <a-tab-pane key="claude-code" tab="Claude Code">
                <div class="tool-content">
                  <div class="tool-meta">
                    <a-icon type="code" class="tool-meta-icon" />
                    <span>Claude Code CLI 官方转发</span>
                  </div>
                  <div class="terminal-block">
                    <div class="terminal-header">
                      <span class="dot red"></span><span class="dot yellow"></span><span class="dot green"></span>
                      <span class="terminal-title">Environment Setup</span>
                      <a-icon 
                        :type="copyStates['claude-code'] ? 'check' : 'copy'" 
                        class="terminal-copy" 
                        @click="handleCopy(claudeCodeEnv, 'claude-code')" 
                      />
                    </div>
                    <pre class="terminal-body"><code>{{ claudeCodeEnv }}</code></pre>
                  </div>
                </div>
              </a-tab-pane>

              <!-- Codex CLI -->
              <a-tab-pane key="codex" tab="Codex CLI">
                <div class="tool-content">
                  <div class="tool-meta">
                    <a-icon type="setting" class="tool-meta-icon" />
                    <span>JSON 配置文件路径: <code>~/.codex/config.json</code></span>
                  </div>
                  <div class="terminal-block">
                    <div class="terminal-header">
                      <span class="dot red"></span><span class="dot yellow"></span><span class="dot green"></span>
                      <span class="terminal-title">config.json</span>
                      <a-icon 
                        :type="copyStates['codex'] ? 'check' : 'copy'" 
                        class="terminal-copy" 
                        @click="handleCopy(codexConfig, 'codex')" 
                      />
                    </div>
                    <pre class="terminal-body"><code>{{ codexConfig }}</code></pre>
                  </div>
                </div>
              </a-tab-pane>

              <!-- CC Switch -->
              <a-tab-pane key="cc-switch" tab="CC Switch">
                <div class="tool-content">
                  <div class="tool-meta">
                    <a-icon type="swap" class="tool-meta-icon" />
                    <span>手动配置 Claude Code 与 Codex 的供应商参数</span>
                  </div>
                  <a-alert
                    type="warning"
                    show-icon
                    message="Codex 配置必须使用 custom provider"
                    description="model_provider 必须填写 custom，不要写成 openai；base_url 必须使用带 /v1 的 OpenAI 兼容地址。Claude Code 则使用不带 /v1 的 Anthropic 地址。"
                    class="mini-alert cc-switch-alert"
                  />
                  <div class="terminal-block">
                    <div class="terminal-header">
                      <span class="dot red"></span><span class="dot yellow"></span><span class="dot green"></span>
                      <span class="terminal-title">Claude Code settings.json</span>
                      <a-icon
                        :type="copyStates['cc-switch-claude'] ? 'check' : 'copy'"
                        class="terminal-copy"
                        @click="handleCopy(ccSwitchClaudeConfig, 'cc-switch-claude')"
                      />
                    </div>
                    <pre class="terminal-body"><code>{{ ccSwitchClaudeConfig }}</code></pre>
                  </div>

                  <div class="terminal-block">
                    <div class="terminal-header">
                      <span class="dot red"></span><span class="dot yellow"></span><span class="dot green"></span>
                      <span class="terminal-title">Codex config.toml</span>
                      <a-icon
                        :type="copyStates['cc-switch-codex'] ? 'check' : 'copy'"
                        class="terminal-copy"
                        @click="handleCopy(ccSwitchCodexConfig, 'cc-switch-codex')"
                      />
                    </div>
                    <pre class="terminal-body"><code>{{ ccSwitchCodexConfig }}</code></pre>
                  </div>
                </div>
              </a-tab-pane>

              <!-- OpenClaw -->
              <a-tab-pane key="openclaw" tab="OpenClaw">
                <div class="tool-content">
                  <div class="tool-meta">
                    <a-icon type="appstore" class="tool-meta-icon" />
                    <span>OpenClaw 多模型配置示例</span>
                  </div>
                  <div class="terminal-block">
                    <div class="terminal-header">
                      <span class="dot red"></span><span class="dot yellow"></span><span class="dot green"></span>
                      <span class="terminal-title">OpenClaw Config</span>
                      <a-icon 
                        :type="copyStates['openclaw'] ? 'check' : 'copy'" 
                        class="terminal-copy" 
                        @click="handleCopy(openclawAnthropicConfig, 'openclaw')" 
                      />
                    </div>
                    <pre class="terminal-body"><code>{{ openclawAnthropicConfig }}</code></pre>
                  </div>
                </div>
              </a-tab-pane>
            </a-tabs>
            </div>
          </div>
        </div>
      </section>

      <!-- Step 3: API Protocols -->
      <section class="step-section" id="section-protocol">
        <div class="section-card-glass">
          <div class="section-badge">03</div>
          <div class="section-content">
            <h2 class="section-title">API 协议深度集成</h2>
            <p>为您提供 OpenAI、Anthropic 官方 SDK 及 Websocket 流式协议的代码示例。</p>

            <a-tabs v-model="protocolTab" class="glass-tabs">
              <a-tab-pane key="openai" tab="OpenAI SDK">
                <div class="protocol-box">
                  <div class="endpoint-line">
                    <span class="e-method">POST</span>
                    <code class="e-url">{{ relayOpenaiBase }}/chat/completions</code>
                  </div>
                  <div class="code-editor-block">
                    <a-tabs size="small" type="card" class="editor-tabs">
                      <a-tab-pane key="py" tab="Python">
                        <div class="editor-content">
                          <a-icon :type="copyStates['p-openai'] ? 'check' : 'copy'" class="editor-copy" @click="handleCopy(openaiPythonCode, 'p-openai')" />
                          <pre><code>{{ openaiPythonCode }}</code></pre>
                        </div>
                      </a-tab-pane>
                      <a-tab-pane key="js" tab="Node.js">
                        <div class="editor-content">
                          <a-icon :type="copyStates['n-openai'] ? 'check' : 'copy'" class="editor-copy" @click="handleCopy(openaiNodeCode, 'n-openai')" />
                          <pre><code>{{ openaiNodeCode }}</code></pre>
                        </div>
                      </a-tab-pane>
                    </a-tabs>
                  </div>
                </div>
              </a-tab-pane>

              <a-tab-pane key="anthropic" tab="Anthropic SDK">
                <div class="protocol-box">
                  <div class="endpoint-line">
                    <span class="e-method purple">POST</span>
                    <code class="e-url">{{ relayBase }}/v1/messages</code>
                  </div>
                  <div class="code-editor-block">
                    <a-tabs size="small" type="card" class="editor-tabs">
                      <a-tab-pane key="py" tab="Python">
                        <div class="editor-content">
                          <a-icon :type="copyStates['p-anth'] ? 'check' : 'copy'" class="editor-copy" @click="handleCopy(anthropicPythonCode, 'p-anth')" />
                          <pre><code>{{ anthropicPythonCode }}</code></pre>
                        </div>
                      </a-tab-pane>
                      <a-tab-pane key="curl" tab="cURL">
                        <div class="editor-content">
                          <a-icon :type="copyStates['c-anth'] ? 'check' : 'copy'" class="editor-copy" @click="handleCopy(anthropicCurlCode, 'c-anth')" />
                          <pre><code>{{ anthropicCurlCode }}</code></pre>
                        </div>
                      </a-tab-pane>
                    </a-tabs>
                  </div>
                </div>
              </a-tab-pane>

              <a-tab-pane key="images" tab="图像 API">
                <div class="protocol-box">
                  <div class="api-doc-card" id="section-image-generation">
                    <div class="api-doc-title">图片生成接口</div>
                    <div class="endpoint-line">
                      <span class="e-method green">POST</span>
                      <code class="e-url">{{ relayOpenaiBase }}/images/generations</code>
                    </div>
                    <div class="endpoint-line endpoint-line-secondary">
                      <span class="e-method green">POST</span>
                      <code class="e-url">{{ relayOpenaiBase }}/image/created</code>
                    </div>
                    <p class="api-doc-intro">
                      用于文生图，两个接口都可用，均为非流式 HTTP 调用；服务端会等待上游返回有效 <code>b64_json</code> 图片后再计费。
                      推荐传入 <code>model</code>、<code>prompt</code>、<code>response_format</code>、<code>image_size</code>、<code>aspect_ratio</code>、<code>quality</code>、<code>n</code>。
                    </p>
                    <p class="api-doc-intro">
                      当前支持的图片模型包括 <code>gemini-2.5-flash-image</code>、<code>gemini-3.1-flash-image-preview</code>、
                      <code>gemini-3-pro-image-preview</code> 和 <code>gpt-image-2</code>。
                      当前系统统一支持 <code>1K/2K/4K</code> 分辨率档位，部分 Gemini 模型还兼容 <code>512</code>；
                      常用比例支持 <code>1:1</code>、<code>16:9</code>、<code>9:16</code>、<code>3:2</code>、<code>2:3</code>、<code>4:3</code>、<code>3:4</code>、<code>5:4</code>、<code>4:5</code>、<code>21:9</code>。
                    </p>
                    <p class="api-doc-intro">
                      <code>gpt-image-2</code> 支持 <code>quality=low/medium/high</code> 和 <code>n=1/2/4</code> 多图生成，系统会在 <code>data</code> 数组中返回多张图片；
                      实际像素尺寸会按当前可用渠道自动映射。为提高多渠道 fallback 成功率，优先使用 <code>image_size + aspect_ratio</code>，仅在明确需要渠道专属像素时再传 <code>size</code>。
                    </p>
                    <p class="api-doc-intro">
                      生图耗时可能超过 100 秒，客户端建议将 HTTP timeout 设置为 <code>600</code> 秒以上。
                      也可通过 <code>{{ relayOpenaiBase }}/responses</code> 使用 Responses 协议调用 <code>image_generation</code> 工具，工具内必须指定图片模型。
                    </p>

                    <div class="code-editor-block">
                      <a-tabs size="small" type="card" class="editor-tabs">
                        <a-tab-pane key="img-gen-py" tab="Python">
                          <div class="editor-content">
                            <a-icon :type="copyStates['img-gen-py'] ? 'check' : 'copy'" class="editor-copy" @click="handleCopy(imageGenerationPythonCode, 'img-gen-py')" />
                            <pre><code>{{ imageGenerationPythonCode }}</code></pre>
                          </div>
                        </a-tab-pane>
                        <a-tab-pane key="img-gen-curl" tab="cURL">
                          <div class="editor-content">
                            <a-icon :type="copyStates['img-gen-curl'] ? 'check' : 'copy'" class="editor-copy" @click="handleCopy(imageGenerationCurlCode, 'img-gen-curl')" />
                            <pre><code>{{ imageGenerationCurlCode }}</code></pre>
                          </div>
                        </a-tab-pane>
                      </a-tabs>
                    </div>

                    <div class="api-doc-title">请求参数</div>
                    <div class="api-doc-table">
                      <div class="api-doc-row api-doc-head api-doc-row-req">
                        <span>参数</span>
                        <span>必填</span>
                        <span>说明</span>
                      </div>
                      <div v-for="item in imageGenerationRequestFields" :key="`gen-${item.name}`" class="api-doc-row api-doc-row-req">
                        <span><code>{{ item.name }}</code></span>
                        <span>{{ item.required }}</span>
                        <span>{{ item.description }}</span>
                      </div>
                    </div>

                    <div class="api-doc-title">返回字段</div>
                    <div class="api-doc-table">
                      <div class="api-doc-row api-doc-head api-doc-row-res">
                        <span>字段</span>
                        <span>说明</span>
                        <span>示例</span>
                      </div>
                      <div v-for="item in imageGenerationResponseFields" :key="`gen-res-${item.name}`" class="api-doc-row api-doc-row-res">
                        <span><code>{{ item.name }}</code></span>
                        <span>{{ item.description }}</span>
                        <span>{{ item.example }}</span>
                      </div>
                    </div>

                    <div class="api-doc-title">响应示例</div>
                    <div class="code-editor-block">
                      <div class="editor-content">
                        <a-icon :type="copyStates['img-gen-res'] ? 'check' : 'copy'" class="editor-copy" @click="handleCopy(imageGenerationResponseCode, 'img-gen-res')" />
                        <pre><code>{{ imageGenerationResponseCode }}</code></pre>
                      </div>
                    </div>
                  </div>

                  <div class="api-doc-card" id="section-image-edit">
                    <div class="api-doc-title">图片编辑接口</div>
                    <div class="endpoint-line">
                      <span class="e-method gold">POST</span>
                      <code class="e-url">{{ relayOpenaiBase }}/image/edit</code>
                    </div>
                    <div class="endpoint-line endpoint-line-secondary">
                      <span class="e-method gold">POST</span>
                      <code class="e-url">{{ relayOpenaiBase }}/images/edits</code>
                    </div>
                    <p class="api-doc-intro">
                      用于上传原图后进行编辑，采用 <code>multipart/form-data</code>。
                      当前支持的编辑模型为 <code>gpt-image-2</code>，系统会在返回有效图片后按实际有效图片数扣除图片积分。
                    </p>
                    <p class="api-doc-intro">
                      编辑接口支持重复上传多个 <code>image</code> 字段，系统会将多张图片一并提交给上游进行组合编辑；<code>n</code> 固定为 <code>1</code>。
                    </p>

                    <div class="code-editor-block">
                      <a-tabs size="small" type="card" class="editor-tabs">
                        <a-tab-pane key="img-edit-py" tab="Python">
                          <div class="editor-content">
                            <a-icon :type="copyStates['img-edit-py'] ? 'check' : 'copy'" class="editor-copy" @click="handleCopy(imageEditPythonCode, 'img-edit-py')" />
                            <pre><code>{{ imageEditPythonCode }}</code></pre>
                          </div>
                        </a-tab-pane>
                        <a-tab-pane key="img-edit-curl" tab="cURL">
                          <div class="editor-content">
                            <a-icon :type="copyStates['img-edit-curl'] ? 'check' : 'copy'" class="editor-copy" @click="handleCopy(imageEditCurlCode, 'img-edit-curl')" />
                            <pre><code>{{ imageEditCurlCode }}</code></pre>
                          </div>
                        </a-tab-pane>
                      </a-tabs>
                    </div>

                    <div class="api-doc-title">请求参数</div>
                    <div class="api-doc-table">
                      <div class="api-doc-row api-doc-head api-doc-row-req">
                        <span>参数</span>
                        <span>必填</span>
                        <span>说明</span>
                      </div>
                      <div v-for="item in imageEditRequestFields" :key="`edit-${item.name}`" class="api-doc-row api-doc-row-req">
                        <span><code>{{ item.name }}</code></span>
                        <span>{{ item.required }}</span>
                        <span>{{ item.description }}</span>
                      </div>
                    </div>

                    <div class="api-doc-title">返回字段</div>
                    <div class="api-doc-table">
                      <div class="api-doc-row api-doc-head api-doc-row-res">
                        <span>字段</span>
                        <span>说明</span>
                        <span>示例</span>
                      </div>
                      <div v-for="item in imageEditResponseFields" :key="`edit-res-${item.name}`" class="api-doc-row api-doc-row-res">
                        <span><code>{{ item.name }}</code></span>
                        <span>{{ item.description }}</span>
                        <span>{{ item.example }}</span>
                      </div>
                    </div>

                    <div class="api-doc-title">响应示例</div>
                    <div class="code-editor-block">
                      <div class="editor-content">
                        <a-icon :type="copyStates['img-edit-res'] ? 'check' : 'copy'" class="editor-copy" @click="handleCopy(imageEditResponseCode, 'img-edit-res')" />
                        <pre><code>{{ imageEditResponseCode }}</code></pre>
                      </div>
                    </div>
                  </div>

                  <a-alert message="注意" description="图像接口不支持 stream；图片生成和图片编辑都会在返回有效 b64_json 图片后按实际有效图片数计费。" type="warning" class="mini-alert" />
                </div>
              </a-tab-pane>

              <a-tab-pane key="video" tab="视频 API">
                <div class="protocol-box">
                  <div class="api-doc-card" id="section-video">
                    <div class="api-doc-title">视频生成接口</div>
                    <div class="endpoint-line">
                      <span class="e-method green">POST</span>
                      <code class="e-url">{{ relayOpenaiBase }}/videos</code>
                    </div>
                    <div class="endpoint-line endpoint-line-secondary">
                      <span class="e-method green">POST</span>
                      <code class="e-url">{{ relayOpenaiBase }}/created/video</code>
                    </div>
                    <p class="api-doc-intro">
                      当前对外视频模型包括 <code>grok-video</code>、<code>video-ds-2.0</code>、<code>video-ds-2.0-fast</code>。推荐使用 <code>/created/video</code>，系统会创建上游视频任务、轮询至完成后返回
                      <code>content_url</code>；<code>/videos</code> 保持异步任务模式，创建任务后通过查询与下载接口获取结果。
                      文生视频不上传参考图，图生视频对外统一通过 <code>input_reference[]</code> 上传参考图；系统会自动适配不同上游的视频字段。
                    </p>

                    <div class="code-editor-block">
                      <a-tabs size="small" type="card" class="editor-tabs">
                        <a-tab-pane key="video-curl" tab="cURL">
                          <div class="editor-content">
                            <a-icon :type="copyStates['video-curl'] ? 'check' : 'copy'" class="editor-copy" @click="handleCopy(videoCreateCurlCode, 'video-curl')" />
                            <pre><code>{{ videoCreateCurlCode }}</code></pre>
                          </div>
                        </a-tab-pane>
                      </a-tabs>
                    </div>

                    <div class="api-doc-title">请求参数</div>
                    <div class="api-doc-table">
                      <div class="api-doc-row api-doc-head api-doc-row-req">
                        <span>参数</span>
                        <span>必填</span>
                        <span>说明</span>
                      </div>
                      <div v-for="item in videoCreateRequestFields" :key="`video-${item.name}`" class="api-doc-row api-doc-row-req">
                        <span><code>{{ item.name }}</code></span>
                        <span>{{ item.required }}</span>
                        <span>{{ item.description }}</span>
                      </div>
                    </div>
                  </div>

                  <a-alert message="注意" description="视频接口使用 multipart/form-data，文生视频只传 prompt，图生视频额外上传 input_reference[]。video-ds-2.0/video-ds-2.0-fast 当前固定 15 秒；/created/video 可能同步等待到 20 分钟，业务客户端 HTTP timeout 建议设置为 1200 秒以上。具体计费方式以模型列表展示为准。" type="warning" class="mini-alert" />
                </div>
              </a-tab-pane>
            </a-tabs>
          </div>
        </div>
      </section>

      <!-- Step 4: Verification -->
      <section class="step-section" id="section-test">
        <div class="section-card-glass">
          <div class="section-badge is-success">OK</div>
          <div class="section-content">
            <h2 class="section-title">验证并开启征程</h2>
            <p>一切就绪，运行简单的 cURL 命令来确认连通性。如果收到回复，恭喜您，魔法生效了！</p>
            
            <div class="terminal-block dark">
              <div class="terminal-header">
                <span class="dot red"></span><span class="dot yellow"></span><span class="dot green"></span>
                <span class="terminal-title">Quick Test</span>
                <a-icon :type="copyStates['test-curl'] ? 'check' : 'copy'" class="terminal-copy" @click="handleCopy(curlTest, 'test-curl')" />
              </div>
              <pre class="terminal-body"><code>{{ curlTest }}</code></pre>
            </div>

            <div class="success-footer">
              <a-icon type="smile" class="smile-icon" />
              <span>现在去 <a @click="$router.push('/user/models')" class="animated-link">模型广场</a> 挑选心仪的模型吧！</span>
            </div>
          </div>
        </div>
      </section>

      <!-- FAQ -->
      <section class="faq-section" id="section-faq">
        <div class="section-header-centered">
          <h2 class="faq-title">常见问题 <span>FAQ</span></h2>
        </div>
        <div class="faq-grid">
          <a-collapse :bordered="false" class="premium-collapse">
            <a-collapse-panel key="1" header="如何切换 OpenAI 和 Anthropic 协议？">
              <p>平台会自动根据请求端点识别协议模型。如果您使用 <code>/v1/chat/completions</code>，系统会自动将任何模型转化为 OpenAI 格式返回；如果您使用 <code>/v1/messages</code>，则按 Anthropic 格式。这意味着您可以跨协议调用任何模型。</p>
            </a-collapse-panel>
            <a-collapse-panel key="2" header="API 地址是否强制要求 /v1 后缀？">
              <p>大多数第三方工具可以自动处理后缀。为保险起见，建议 OpenAI 协议使用 <code>{{ relayOpenaiBase }}</code>，而 Claude Code 等 Anthropic 工具则使用不带 <code>/v1</code> 的 <code>{{ relayBase }}</code>。</p>
            </a-collapse-panel>
          </a-collapse>
        </div>
      </section>
        </main>

        <aside class="quickstart-toc">
          <div class="toc-card">
            <div class="toc-eyebrow">目录</div>
            <div class="toc-title">快速定位</div>
            <div class="toc-groups">
              <div v-for="group in tocGroups" :key="group.title" class="toc-group">
                <div class="toc-group-title">{{ group.title }}</div>
                <button
                  v-for="item in group.children"
                  :key="item.id"
                  type="button"
                  class="toc-link"
                  :class="{ active: activeSection === item.id }"
                  @click="handleTocClick(item)"
                >
                  <a-icon :type="item.icon" />
                  <span>{{ item.name }}</span>
                </button>
              </div>
            </div>
          </div>
        </aside>
      </div>
    </div>
  </div>
</template>

<script>
import { getSiteConfig } from '@/api/user'

export default {
  name: 'QuickStart',
  data() {
    return {
      activeTab: 'claude-code',
      protocolTab: 'openai',
      activeSection: 'key',
      apiBase: '',
      copyStates: {},
      scrollRaf: null,
      scrollContainer: null,
      tocGroups: [
        {
          title: '接入准备',
          children: [
            { id: 'key', name: '认证凭据', icon: 'lock', section: 'key' }
          ]
        },
        {
          title: '工具配置',
          children: [
            { id: 'claude-code', name: 'Claude Code', icon: 'code', section: 'config', activeTab: 'claude-code' },
            { id: 'codex', name: 'Codex CLI', icon: 'setting', section: 'config', activeTab: 'codex' },
            { id: 'cc-switch', name: 'CC Switch', icon: 'swap', section: 'config', activeTab: 'cc-switch' },
            { id: 'openclaw', name: 'OpenClaw', icon: 'appstore', section: 'config', activeTab: 'openclaw' }
          ]
        },
        {
          title: '协议与媒体',
          children: [
            { id: 'openai', name: 'OpenAI SDK', icon: 'api', section: 'protocol', protocolTab: 'openai' },
            { id: 'anthropic', name: 'Anthropic SDK', icon: 'branches', section: 'protocol', protocolTab: 'anthropic' },
            { id: 'image-generation', name: '图片生成', icon: 'picture', section: 'protocol', target: 'image-generation', protocolTab: 'images' },
            { id: 'image-edit', name: '图片编辑', icon: 'edit', section: 'protocol', target: 'image-edit', protocolTab: 'images' },
            { id: 'video', name: '视频生成', icon: 'video-camera', section: 'protocol', target: 'video', protocolTab: 'video' }
          ]
        },
        {
          title: '验证与排错',
          children: [
            { id: 'test', name: '连通测试', icon: 'rocket', section: 'test' },
            { id: 'faq', name: '常见问题', icon: 'question-circle', section: 'faq' }
          ]
        }
      ]
    }
  },
  created() {
    this.applyRouteTab()
    this.fetchSiteConfig()
  },
  mounted() {
    this.$nextTick(() => {
      this.scrollContainer = this.$el.closest('.user-content') || window
      this.updateActiveSection()
      this.scrollContainer.addEventListener('scroll', this.handleScroll, { passive: true })
    })
  },
  beforeDestroy() {
    if (this.scrollContainer) {
      this.scrollContainer.removeEventListener('scroll', this.handleScroll)
    }
    if (this.scrollRaf) {
      cancelAnimationFrame(this.scrollRaf)
      this.scrollRaf = null
    }
  },
  watch: {
    '$route.query.tab'() {
      this.applyRouteTab()
    },
    activeTab(value) {
      if (this.activeSection === 'claude-code' || this.activeSection === 'codex' || this.activeSection === 'cc-switch' || this.activeSection === 'openclaw') {
        this.activeSection = value
      }
    },
    protocolTab(value) {
      if (this.activeSection === 'openai' || this.activeSection === 'anthropic') {
        this.activeSection = value
      } else if (value === 'images' && !['image-generation', 'image-edit'].includes(this.activeSection)) {
        this.activeSection = 'image-generation'
      } else if (value === 'video') {
        this.activeSection = 'video'
      }
    }
  },
  computed: {
    relayBase() {
      return (this.apiBase || '').trim().replace(/\/+$/, '').replace(/\/v1$/i, '')
    },
    relayOpenaiBase() {
      return this.relayBase ? `${this.relayBase}/v1` : ''
    },
    relayWsBase() {
      return this.relayBase.replace(/^https?:/, 'wss:')
    },
    claudeCodeEnv() {
      return `# 设置环境变量并启动终端集成
export ANTHROPIC_BASE_URL="${this.relayBase}"
export ANTHROPIC_API_KEY="sk-你的密钥"

claude`
    },
    codexConfig() {
      return `{
  "baseUrl": "${this.relayOpenaiBase}",
  "apiKey": "sk-你的密钥",
  "model": "gpt-5.1-o1",
  "temperature": 0.5
}`
    },
    ccSwitchClaudeConfig() {
      return `{
  "env": {
    "ANTHROPIC_AUTH_TOKEN": "sk-你的密钥",
    "ANTHROPIC_BASE_URL": "${this.relayBase}",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "claude-haiku-4-5",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "claude-opus-4-8",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "claude-sonnet-4-6",
    "ANTHROPIC_MODEL": "claude-opus-4-8",
    "ANTHROPIC_REASONING_MODEL": "claude-sonnet-4-5-thinking"
  },
  "includeCoAuthoredBy": false,
  "model": "opus",
  "enabledPlugins": {
    "warp@claude-code-warp": true
  },
  "extraKnownMarketplaces": {
    "claude-code-warp": {
      "source": {
        "source": "github",
        "repo": "warpdotdev/claude-code-warp"
      }
    }
  },
  "skipDangerousModePermissionPrompt": true
}`
    },
    ccSwitchCodexConfig() {
      return `# 必须使用 custom，不要写成 model_provider = "openai"
# Codex 的 base_url 必须带 /v1
model_provider = "custom"
base_url = "${this.relayOpenaiBase}"
model = "gpt-5.5"
model_reasoning_effort = "high"
disable_response_storage = true

model_context_window = 1000000
model_auto_compact_token_limit = 1000000
service_tier = "default"`
    },
    openclawAnthropicConfig() {
      return `{
  "api": "anthropic-messages",
  "baseUrl": "${this.relayBase}",
  "apiKey": "sk-你的密钥",
  "model": "claude-3-7-sonnet"
}`
    },
    openaiPythonCode() {
      return `from openai import OpenAI

client = OpenAI(
    api_key="sk-你的密钥",
    base_url="${this.relayOpenaiBase}",
)

res = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(res.choices[0].message.content)`
    },
    openaiNodeCode() {
      return `import OpenAI from "openai";

const client = new OpenAI({
  apiKey: "sk-你的密钥",
  baseURL: "${this.relayOpenaiBase}",
});

const res = await client.chat.completions.create({
  model: "gpt-4o",
  messages: [{ role: "user", content: "Hi!" }],
});
console.log(res.choices[0].message.content);`
    },
    anthropicPythonCode() {
      return `from anthropic import Anthropic

client = Anthropic(
    api_key="sk-你的密钥",
    base_url="${this.relayBase}",
)

msg = client.messages.create(
    model="claude-3-5-sonnet",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hi there!"}]
)
print(msg.content[0].text)`
    },
    anthropicCurlCode() {
      return `curl -X POST "${this.relayBase}/v1/messages" \\
  -H "x-api-key: sk-你的密钥" \\
  -H "anthropic-version: 2023-06-01" \\
  -d '{
    "model": "claude-3-5-sonnet",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "Hi!"}]
  }'`
    },
    imageGenerationPythonCode() {
      return `import requests
import base64
import json
from pathlib import Path

BASE_URL = "${this.relayOpenaiBase}"
API_KEY = "sk-你的密钥"
TIMEOUT_SECONDS = 600


def api_headers(json_request=True):
    headers = {"Authorization": f"Bearer {API_KEY}"}
    if json_request:
        headers["Content-Type"] = "application/json"
    return headers


def parse_error(resp):
    try:
        payload = resp.json()
        err = payload.get("error") if isinstance(payload, dict) else None
        if isinstance(err, dict) and err.get("message"):
            return err["message"]
        if isinstance(payload, dict):
            return payload.get("message") or payload.get("detail") or resp.text
    except Exception:
        pass
    return resp.text


def decode_image_b64(value):
    raw = str(value or "").strip()
    if raw.startswith("data:") and "," in raw:
        raw = raw.split(",", 1)[1]
    raw = "".join(raw.split())
    raw += "=" * ((4 - len(raw) % 4) % 4)
    data = base64.b64decode(raw, validate=True)
    if data.startswith(b"\\x89PNG\\r\\n\\x1a\\n"):
        return data, ".png"
    if data.startswith(b"\\xff\\xd8\\xff"):
        return data, ".jpg"
    if data.startswith(b"GIF87a") or data.startswith(b"GIF89a"):
        return data, ".gif"
    if len(data) >= 12 and data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return data, ".webp"
    raise ValueError("响应中的 b64_json 不是受支持的图片格式")


def save_image_items(items, prefix):
    saved = []
    for index, item in enumerate(items, start=1):
        image_bytes, suffix = decode_image_b64(item["b64_json"])
        path = Path(f"{prefix}_{index}{suffix}")
        path.write_bytes(image_bytes)
        saved.append(str(path))
    return saved


def create_image():
    payload = {
        "model": "gpt-image-2",
        "prompt": "生成一张 16:9 横屏、2K 细节的赛博朋克城市夜景海报",
        "response_format": "b64_json",
        "image_size": "2K",
        "aspect_ratio": "16:9",
        "quality": "high",
        "n": 2
    }
    resp = requests.post(
        f"{BASE_URL}/images/generations",
        headers=api_headers(),
        json=payload,
        timeout=TIMEOUT_SECONDS,
    )
    if not resp.ok:
        raise RuntimeError(f"图片生成失败 HTTP {resp.status_code}: {parse_error(resp)}")
    result = resp.json()
    data = result.get("data") or []
    if not data:
        raise RuntimeError("图片生成成功但 data 为空")
    saved = save_image_items(data, "generated")
    print("图片生成保存：", saved)
    print("计费信息：", json.dumps(result.get("usage", {}), ensure_ascii=False, indent=2))
    return result


def create_image_with_responses():
    payload = {
        "model": "gpt-5.4-mini",
        "stream": False,
        "input": "生成一张 16:9 横屏、2K 细节的赛博朋克城市夜景海报",
        "tools": [{
            "type": "image_generation",
            "model": "gpt-image-2",
            "image_size": "2K",
            "aspect_ratio": "16:9",
            "quality": "high",
            "n": 2
        }],
        "tool_choice": {"type": "image_generation"}
    }
    resp = requests.post(
        f"{BASE_URL}/responses",
        headers=api_headers(),
        json=payload,
        timeout=TIMEOUT_SECONDS,
    )
    if not resp.ok:
        raise RuntimeError(f"Responses 生图失败 HTTP {resp.status_code}: {parse_error(resp)}")
    result = resp.json()
    image_items = [
        {"b64_json": item["result"]}
        for item in result.get("output", [])
        if item.get("type") == "image_generation_call" and item.get("result")
    ]
    if not image_items:
        raise RuntimeError("Responses 生图完成但 output 中没有 image_generation_call.result")
    saved = save_image_items(image_items, "responses_generated")
    print("Responses 生图保存：", saved)
    print("计费信息：", json.dumps(result.get("usage", {}), ensure_ascii=False, indent=2))
    return result


if __name__ == "__main__":
    create_image()
    # 需要 Responses 协议时取消下一行注释：
    # create_image_with_responses()`
    },
    imageGenerationCurlCode() {
      return `curl -X POST "${this.relayOpenaiBase}/images/generations" \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer sk-你的密钥" \\
  -d '{
    "model": "gpt-image-2",
    "prompt": "生成一张 16:9 横屏、2K 细节的赛博朋克城市夜景海报",
    "response_format": "b64_json",
    "image_size": "2K",
    "aspect_ratio": "16:9",
    "quality": "high",
    "n": 2
  }'`
    },
    imageEditPythonCode() {
      return `import requests
import base64
from pathlib import Path

url = "${this.relayOpenaiBase}/image/edit"
headers = {
    "Authorization": "Bearer sk-你的密钥"
}
files = [
    ("image", ("image1.png", open("image1.png", "rb"), "image/png")),
    ("image", ("image2.png", open("image2.png", "rb"), "image/png"))
]
data = {
    "model": "gpt-image-2",
    "prompt": "把这两张图融合成一张赛博朋克海报，保留主体并加强霓虹灯氛围",
    "response_format": "b64_json",
    "image_size": "1K",
    "aspect_ratio": "1:1",
    "quality": "high",
    "n": "1"
}

try:
    resp = requests.post(url, headers=headers, files=files, data=data, timeout=600)
    resp.raise_for_status()
    result = resp.json()
    for index, item in enumerate(result.get("data", []), start=1):
        image_bytes = base64.b64decode(item["b64_json"], validate=True)
        Path(f"edited_{index}.png").write_bytes(image_bytes)
    print(result)
finally:
    for _, (_, file_obj, _) in files:
        file_obj.close()`
    },
    imageEditCurlCode() {
      return `curl -X POST "${this.relayOpenaiBase}/image/edit" \\
  -H "Authorization: Bearer sk-你的密钥" \\
  -F "model=gpt-image-2" \\
  -F "prompt=把这些图片融合成赛博朋克风格海报，增强霓虹灯与夜景氛围" \\
  -F "image=@image1.png" \\
  -F "image=@image2.png" \\
  -F "response_format=b64_json" \\
  -F "image_size=1K" \\
  -F "aspect_ratio=1:1" \\
  -F "quality=high" \\
  -F "n=1"`
    },
    videoCreateCurlCode() {
      return `# video-ds-2.0-fast 图生视频：同步等待任务完成并返回 content_url
curl -X POST "${this.relayOpenaiBase}/created/video" \\
  -H "Authorization: Bearer sk-你的密钥" \\
  -F "model=video-ds-2.0-fast" \\
  -F "prompt=让参考图中的主体自然运动，电影感镜头推进" \\
  -F "seconds=15" \\
  -F "size=1280x720" \\
  -F "input_reference[]=@reference.png"

# grok-video 文生视频：同步等待任务完成并返回 content_url
curl -X POST "${this.relayOpenaiBase}/created/video" \\
  -H "Authorization: Bearer sk-你的密钥" \\
  -F "model=grok-video" \\
  -F "prompt=霓虹雨夜街头，电影感慢镜头追拍" \\
  -F "seconds=10" \\
  -F "size=1792x1024" \\
  -F "resolution_name=720p" \\
  -F "preset=normal"

# 异步模式：先创建任务，再查询与下载
curl -X POST "${this.relayOpenaiBase}/videos" \\
  -H "Authorization: Bearer sk-你的密钥" \\
  -F "model=grok-video" \\
  -F "prompt=未来城市上空飞车穿梭，电影感航拍镜头" \\
  -F "seconds=10" \\
  -F "size=1792x1024" \\
  -F "resolution_name=720p" \\
  -F "preset=normal"

curl "${this.relayOpenaiBase}/videos/video_xxx" \\
  -H "Authorization: Bearer sk-你的密钥"

curl -L "${this.relayOpenaiBase}/videos/video_xxx/content" \\
  -H "Authorization: Bearer sk-你的密钥" \\
  -o result.mp4`
    },
    imageGenerationRequestFields() {
      return [
        { name: 'model', required: '是', description: '要调用的图片模型名称，例如 gemini-2.5-flash-image、gemini-3.1-flash-image-preview、gemini-3-pro-image-preview 或 gpt-image-2。' },
        { name: 'prompt', required: '是', description: '生图提示词，即你希望模型生成的图片内容描述。' },
        { name: 'response_format', required: '否', description: '返回格式，当前仅支持 b64_json。建议固定传 b64_json。' },
        { name: 'image_size', required: '否', description: '推荐的分辨率档位参数，当前主要支持 1K、2K、4K；部分 Gemini 模型兼容 512。系统会按模型与渠道能力计费并映射到实际像素尺寸。' },
        { name: 'aspect_ratio', required: '否', description: '推荐的图片比例，支持 1:1、16:9、9:16、3:2、2:3、4:3、3:4、5:4、4:5、21:9。与 image_size 组合后会自动映射为渠道可用尺寸。' },
        { name: 'quality', required: '否', description: '图片质量，支持 low、medium、high；OpenAI/GeeK2API 兼容图片渠道会透传，未传时系统默认按 high 处理。' },
        { name: 'imageSize', required: '否', description: '与 image_size 等价的驼峰写法，主要用于 Google/Gemini 兼容调用。' },
        { name: 'size', required: '否', description: '高级兼容参数。可直接传渠道支持的像素尺寸，例如 2048x1152、1152x2048、3840x2160 等；显式 size 优先级更高，但可能降低跨渠道 fallback 成功率。' },
        { name: 'n', required: '否', description: '期望图片数量。gpt-image-2 当前支持 1、2、4，并会在 data 数组返回对应张数；其他图片模型通常仅支持 1。' },
        { name: 'timeout', required: '客户端设置', description: '生图可能超过 100 秒，建议客户端 HTTP timeout 设置为 600 秒以上。' },
        { name: 'stream', required: '否', description: '不支持。若传 true 会返回错误。' }
      ]
    },
    imageEditRequestFields() {
      return [
        { name: 'model', required: '是', description: '当前编辑图片请传支持该能力的模型，例如 gpt-image-2。' },
        { name: 'prompt', required: '是', description: '编辑说明，描述你希望对原图进行的修改。' },
        { name: 'image', required: '是', description: '待编辑的原图文件，通过 multipart/form-data 上传。支持重复传多个 image 字段进行多图组合编辑。' },
        { name: 'response_format', required: '否', description: '当前仅支持 b64_json，建议固定传 b64_json。' },
        { name: 'image_size', required: '否', description: '目标分辨率档位，推荐传 1K、2K、4K；系统会按渠道能力映射为实际 size。' },
        { name: 'aspect_ratio', required: '否', description: '目标构图比例，支持 1:1、16:9、9:16、3:2、2:3、4:3、3:4、5:4、4:5、21:9。' },
        { name: 'quality', required: '否', description: '图片质量，支持 low、medium、high；未传时默认 high。' },
        { name: 'size', required: '否', description: '高级兼容参数。可直接传渠道支持的像素尺寸；建议优先使用 image_size + aspect_ratio。' },
        { name: 'n', required: '否', description: '当前统一固定为 1。' }
      ]
    },
    videoCreateRequestFields() {
      return [
        { name: 'model', required: '是', description: '视频模型名称，例如 grok-video、video-ds-2.0 或 video-ds-2.0-fast。' },
        { name: 'prompt', required: '是', description: '视频生成提示词，文生视频和图生视频都使用该字段。' },
        { name: 'seconds', required: '否', description: '视频长度。grok-video 支持 6、10、12、16、20；video-ds-2.0/video-ds-2.0-fast 当前固定 15。' },
        { name: 'size', required: '否', description: '画面尺寸。常用 1280x720、720x1280、1024x1024；video-ds 还支持 848x480、1696x960、1920x1080。' },
        { name: 'resolution_name', required: '否', description: 'Grok 视频清晰度档位，支持 480p 或 720p；video-ds 模型无需传该字段，如传入也必须符合系统兼容枚举。' },
        { name: 'preset', required: '否', description: 'Grok 视频生成预设，支持 fun、normal、spicy、custom；video-ds 模型无需传该字段，如传入也必须符合系统兼容枚举。' },
        { name: 'input_reference[]', required: '否', description: '图生视频参考图。对外统一使用该字段；系统内部会按渠道适配，例如 zz1cc 使用 input_reference。' }
      ]
    },
    imageGenerationResponseFields() {
      return [
        { name: 'created', description: '响应创建时间戳。', example: '1710000000' },
        { name: 'model', description: '本次请求使用的模型名。', example: 'gpt-image-2' },
        { name: 'request_id', description: '平台生成的请求 ID，可用于排查日志。', example: 'uuid' },
        { name: 'data[].b64_json', description: '图片的 Base64 内容，需要业务侧自行解码。', example: 'iVBORw0KGgoAAA...' },
        { name: 'data[].mime_type', description: '图片 MIME 类型。', example: 'image/png' },
        { name: 'usage.image_count', description: '本次实际返回的图片张数。', example: '2' },
        { name: 'usage.image_size', description: '本次请求生效的图片分辨率档位。', example: '1K' },
        { name: 'usage.billing_type', description: '计费类型。图片接口统一为 image_credit。', example: 'image_credit' },
        { name: 'usage.image_credits_charged', description: '本次调用扣除的总图片积分；多图时会按张数累加。', example: '1.0' },
        { name: 'usage.model_multiplier', description: '当前模型的单张积分倍率。', example: '0.5' },
        { name: 'usage.request_type', description: '本次调用类型，文生图返回 image_generation。', example: 'image_generation' }
      ]
    },
    imageEditResponseFields() {
      return [
        { name: 'created', description: '响应创建时间戳。', example: '1710000000' },
        { name: 'model', description: '本次请求使用的模型名。', example: 'gpt-image-2' },
        { name: 'request_id', description: '平台生成的请求 ID，可用于排查日志。', example: 'uuid' },
        { name: 'data[].b64_json', description: '编辑结果图片的 Base64 内容，需要业务侧自行解码。', example: 'iVBORw0KGgoAAA...' },
        { name: 'data[].mime_type', description: '图片 MIME 类型。', example: 'image/png' },
        { name: 'usage.image_size', description: '本次请求生效的图片分辨率档位。', example: '1K' },
        { name: 'usage.billing_type', description: '计费类型。图片接口统一为 image_credit。', example: 'image_credit' },
        { name: 'usage.image_credits_charged', description: '本次调用扣除的图片积分。', example: '0.5' },
        { name: 'usage.model_multiplier', description: '当前模型配置的倍率。', example: '0.5' },
        { name: 'usage.request_type', description: '本次调用类型，图片编辑返回 image_edit。', example: 'image_edit' }
      ]
    },
    imageGenerationResponseCode() {
      return `{
  "created": 1710000000,
  "model": "gpt-image-2",
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "data": [
    {
      "b64_json": "iVBORw0KGgoAAAANSUhEUgAA...image1",
      "mime_type": "image/png"
    },
    {
      "b64_json": "iVBORw0KGgoAAAANSUhEUgAA...image2",
      "mime_type": "image/png"
    }
  ],
  "usage": {
    "image_count": 2,
    "image_size": "1K",
    "billing_type": "image_credit",
    "image_credits_charged": 1.0,
    "model_multiplier": 0.5,
    "request_type": "image_generation"
  }
}`
    },
    imageEditResponseCode() {
      return `{
  "created": 1710000000,
  "model": "gpt-image-2",
  "request_id": "550e8400-e29b-41d4-a716-446655440001",
  "data": [
    {
      "b64_json": "iVBORw0KGgoAAAANSUhEUgAA...",
      "mime_type": "image/png"
    }
  ],
  "usage": {
    "image_size": "1K",
    "billing_type": "image_credit",
    "image_credits_charged": 0.5,
    "model_multiplier": 0.5,
    "request_type": "image_edit"
  }
}`
    },
    curlTest() {
      return `curl ${this.relayOpenaiBase}/chat/completions \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer sk-xxxx" \\
  -d '{"model":"gpt-4o","messages":[{"role":"user","content":"Hi"}]}'`
    }
  },
  methods: {
    applyRouteTab() {
      const tab = this.$route.query && this.$route.query.tab
      const allowed = ['claude-code', 'codex', 'cc-switch', 'openclaw']
      if (tab && allowed.indexOf(tab) >= 0) {
        this.activeTab = tab
      }
    },
    async fetchSiteConfig() {
      try {
        const res = await getSiteConfig()
        const config = res.data || {}
        const configuredApiBase = config.quickstart_api_base_url || config.api_base_url
        this.apiBase = configuredApiBase || window.location.origin
      } catch (e) {
        console.error('Failed to fetch site config:', e)
        this.apiBase = window.location.origin
      }
    },
    handleCopy(text, key) {
      this.copyText(text)
      this.$set(this.copyStates, key, true)
      setTimeout(() => {
        this.$set(this.copyStates, key, false)
      }, 2000)
    },
    copyText(text) {
      if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
          this.$message.success('已复制到剪贴板')
        }).catch(() => {
          this.fallbackCopyText(text)
        })
      } else {
        this.fallbackCopyText(text)
      }
    },
    fallbackCopyText(text) {
      const textarea = document.createElement('textarea')
      textarea.value = text
      document.body.appendChild(textarea)
      textarea.select()
      try {
        document.execCommand('copy')
        this.$message.success('已复制到剪贴板')
      } catch (err) {
        this.$message.error('复制失败，请手动选择复制')
      }
      document.body.removeChild(textarea)
    },
    handleTocClick(item) {
      if (item.activeTab) {
        this.activeTab = item.activeTab
      }
      if (item.protocolTab) {
        this.protocolTab = item.protocolTab
      }
      this.activeSection = item.id
      this.$nextTick(() => {
        this.scrollTo(item.target || item.section)
      })
    },
    scrollTo(section) {
      const el = document.getElementById('section-' + section)
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'start' })
      }
    },
    handleScroll() {
      if (this.scrollRaf) return
      this.scrollRaf = requestAnimationFrame(() => {
        this.updateActiveSection()
        this.scrollRaf = null
      })
    },
    updateActiveSection() {
      const sectionIds = ['key', 'config', 'protocol', 'test', 'faq']
      const current = sectionIds
        .map(id => {
          const el = document.getElementById('section-' + id)
          return el ? { id, top: Math.abs(el.getBoundingClientRect().top - 120) } : null
        })
        .filter(Boolean)
        .sort((a, b) => a.top - b.top)[0]

      if (!current) return

      if (current.id === 'config') {
        this.activeSection = this.activeTab
      } else if (current.id === 'protocol') {
        if (this.protocolTab === 'images') {
          this.activeSection = this.getActiveMediaSection()
        } else if (this.protocolTab === 'video') {
          this.activeSection = 'video'
        } else {
          this.activeSection = this.protocolTab
        }
      } else {
        this.activeSection = current.id
      }
    },
    getActiveMediaSection() {
      const mediaIds = ['image-generation', 'image-edit']
      const current = mediaIds
        .map(id => {
          const el = document.getElementById('section-' + id)
          return el ? { id, top: Math.abs(el.getBoundingClientRect().top - 120) } : null
        })
        .filter(Boolean)
        .sort((a, b) => a.top - b.top)[0]
      return current ? current.id : 'image-generation'
    }
  }
}
</script>

<style lang="less" scoped>
.quick-start-page {
  position: relative;
  padding: 0;
  background: transparent;

  .page-container {
    max-width: 1280px;
    margin: 0 auto;
  }

  .content-layout {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 236px;
    align-items: start;
    gap: 16px;
  }

  .quickstart-main {
    min-width: 0;
  }

  .quickstart-toc {
    position: sticky;
    top: 16px;
    align-self: start;
    min-width: 0;
  }

  .toc-card {
    padding: 16px;
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
  }

  .toc-eyebrow {
    color: var(--ios-blue, #007aff);
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
  }

  .toc-title {
    margin-top: 2px;
    color: var(--ios-label-primary, #1c1c1e);
    font-size: 16px;
    font-weight: 700;
  }

  .toc-groups {
    margin-top: 14px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .toc-group-title {
    margin-bottom: 6px;
    color: var(--ios-label-quaternary, #8e8e93);
    font-size: 11.5px;
    font-weight: 600;
  }

  .toc-link {
    width: 100%;
    min-height: 34px;
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 6px 10px;
    border: 1px solid transparent;
    border-radius: 10px;
    background: transparent;
    color: var(--ios-label-secondary, #48484a);
    font-size: 13px;
    font-weight: 500;
    text-align: left;
    cursor: pointer;
    transition: background-color 0.16s ease, border-color 0.16s ease, color 0.16s ease;

    & + .toc-link {
      margin-top: 2px;
    }

    .anticon {
      color: var(--ios-label-quaternary, #8e8e93);
      font-size: 13px;
      flex-shrink: 0;
    }

    &:hover {
      background: var(--ios-hover-bg, rgba(118, 118, 128, 0.065));
      color: var(--ios-blue, #007aff);

      .anticon {
        color: var(--ios-blue, #007aff);
      }
    }

    &.active {
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
      color: var(--ios-blue, #007aff);
      font-weight: 600;

      .anticon {
        color: var(--ios-blue, #007aff);
      }
    }
  }

  /* ===== Hero Section ===== */
  .hero-section {
    margin-bottom: 16px;

    .hero-glass {
      background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      border-radius: 18px;
      box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
      padding: 20px 24px;

      .hero-title {
        font-size: 22px;
        font-weight: 700;
        color: var(--ios-label-primary, #1c1c1e);
        letter-spacing: -0.025em;
        margin: 0 0 6px;
        line-height: 1.25;
      }

      .hero-desc {
        font-size: 13.5px;
        color: var(--ios-label-tertiary, #6e6e73);
        margin: 0;
        line-height: 1.6;
      }
    }
  }

  /* ===== Step Sections ===== */
  .step-section {
    margin-bottom: 16px;
    scroll-margin-top: 80px;
  }

  .section-card-glass {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    padding: 22px 24px;
    display: flex;
    gap: 18px;

    .section-badge {
      width: 40px;
      height: 40px;
      border-radius: 12px;
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
      color: var(--ios-blue, #007aff);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 15px;
      font-weight: 700;
      font-variant-numeric: tabular-nums;
      flex-shrink: 0;

      &.is-success {
        background: var(--ios-green-tint, rgba(52, 199, 89, 0.14));
        color: var(--ios-green, #248a3d);
        font-size: 13px;
      }
    }

    .section-content {
      flex: 1;
      min-width: 0;

      .section-title {
        font-size: 18px;
        font-weight: 700;
        color: var(--ios-label-primary, #1c1c1e);
        margin: 0 0 6px;
        line-height: 1.3;
      }

      p {
        font-size: 13.5px;
        color: var(--ios-label-secondary, #48484a);
        line-height: 1.65;
        margin: 0 0 14px;
      }
    }
  }

  .animated-link {
    color: var(--ios-blue, #007aff);
    font-weight: 600;
    cursor: pointer;

    &:hover {
      color: var(--ios-blue-hover, #0066d6);
      text-decoration: underline;
    }
  }

  .custom-alert {
    border-radius: 12px;
    margin-bottom: 14px;
  }

  /* ===== Config Display ===== */
  .config-display {
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border-radius: 14px;
    padding: 4px 14px;

    .config-row {
      display: flex;
      align-items: center;
      padding: 12px 0;
      gap: 14px;

      & + .config-row {
        border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      }

      .config-label {
        width: 96px;
        font-size: 13px;
        font-weight: 500;
        color: var(--ios-label-tertiary, #6e6e73);
        display: flex;
        align-items: center;
        gap: 6px;
        flex-shrink: 0;
      }

      .config-value-group {
        flex: 1;
        min-width: 0;
        display: flex;
        align-items: center;
        gap: 8px;

        .config-code {
          min-width: 0;
          max-width: 100%;
          overflow-x: auto;
          -webkit-overflow-scrolling: touch;
          background: rgba(255, 255, 255, 0.88);
          padding: 5px 10px;
          border-radius: 8px;
          border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
          font-family: var(--ios-font-mono);
          font-size: 12.5px;
          color: var(--ios-label-primary, #1c1c1e);
          white-space: nowrap;
        }
      }
    }
  }

  .copy-btn-mini {
    color: var(--ios-label-tertiary, #6e6e73);
    flex-shrink: 0;

    &:hover {
      color: var(--ios-blue, #007aff);
    }

    .success-icon {
      color: var(--ios-green, #248a3d);
    }
  }

  /* ===== Tabs & Tool Content ===== */
  .modern-tabs {
    /deep/ .ant-tabs-nav-wrap {
      overflow-x: auto;
    }

    /deep/ .ant-tabs-bar {
      margin-bottom: 16px;
    }

    /deep/ .ant-tabs-tab {
      font-size: 14px;
      font-weight: 500;
    }
  }

  .tool-content {
    .tool-meta {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px 10px;
      margin-bottom: 12px;

      span {
        font-size: 13.5px;
        font-weight: 600;
        color: var(--ios-label-primary, #1c1c1e);
      }

      code {
        background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
        padding: 2px 6px;
        border-radius: 6px;
        font-size: 12px;
        font-family: var(--ios-font-mono);
        word-break: break-all;
      }
    }

    .terminal-block + .terminal-block {
      margin-top: 12px;
    }
  }

  .tool-meta-icon {
    color: var(--ios-blue, #007aff);
    font-size: 18px;
    width: 30px;
    height: 30px;
    border-radius: 8px;
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .cc-switch-alert {
    margin-bottom: 12px;
  }

  /* ===== Terminal Block ===== */
  .terminal-block {
    background: #1c1c1e;
    border-radius: 12px;
    overflow: hidden;
    max-width: 100%;

    &.dark {
      background: #141416;
    }

    .terminal-header {
      background: rgba(255, 255, 255, 0.06);
      padding: 9px 14px;
      display: flex;
      align-items: center;
      gap: 6px;

      .dot {
        width: 9px;
        height: 9px;
        border-radius: 50%;
        flex-shrink: 0;
      }
      .dot.red { background: #ff5f56; }
      .dot.yellow { background: #ffbd2e; }
      .dot.green { background: #27c93f; }

      .terminal-title {
        margin-left: 8px;
        font-size: 11.5px;
        color: rgba(255, 255, 255, 0.55);
        font-weight: 500;
        font-family: var(--ios-font-mono);
        min-width: 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .terminal-copy {
        margin-left: auto;
        color: rgba(255, 255, 255, 0.65);
        cursor: pointer;
        padding: 2px 4px;
        flex-shrink: 0;
        transition: color 0.16s ease;

        &:hover {
          color: #ffffff;
        }
      }
    }

    .terminal-body {
      padding: 14px 16px;
      margin: 0;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;

      code {
        color: #f2f2f7;
        font-family: var(--ios-font-mono);
        font-size: 12.5px;
        line-height: 1.65;
        white-space: pre;
        word-break: normal;
      }
    }
  }

  /* ===== API Integration Section ===== */
  .protocol-box {
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.065));
    border-radius: 14px;
    padding: 16px;
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    width: 100%;
    max-width: 100%;

    .endpoint-line {
      display: flex;
      align-items: flex-start;
      flex-wrap: wrap;
      gap: 8px 10px;
      margin-bottom: 12px;

      .e-method {
        padding: 2px 9px;
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        color: var(--ios-blue, #007aff);
        border-radius: 6px;
        font-weight: 700;
        font-size: 11px;
        font-family: var(--ios-font-mono);
        flex-shrink: 0;

        &.purple {
          background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
          color: var(--ios-indigo, #5856d6);
        }

        &.green {
          background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
          color: var(--ios-green, #248a3d);
        }

        &.gold {
          background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
          color: var(--ios-orange, #c96a00);
        }
      }

      .e-url {
        font-family: var(--ios-font-mono);
        font-size: 13px;
        color: var(--ios-label-primary, #1c1c1e);
        font-weight: 600;
        word-break: break-all;
        overflow-wrap: anywhere;
        min-width: 0;
        flex: 1;
      }
    }
  }

  .endpoint-line-secondary {
    margin-top: 0;
    margin-bottom: 14px;
  }

  .code-editor-block {
    max-width: 100%;

    .editor-tabs {
      /deep/ .ant-tabs-bar {
        margin-bottom: 8px;
        border-bottom: none;
      }

      /deep/ .ant-tabs-tab {
        background: transparent;
        border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
        border-radius: 8px !important;
        margin-right: 6px;
        padding: 0 12px;
        height: 30px;
        line-height: 28px;
        font-size: 12.5px;
        color: var(--ios-label-secondary, #48484a);
      }

      /deep/ .ant-tabs-tab-active {
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        border-color: rgba(0, 122, 255, 0.25);
        color: var(--ios-blue, #007aff);
        font-weight: 600;
      }
    }

    .editor-content {
      position: relative;
      background: #1c1c1e;
      border-radius: 12px;
      padding: 36px 16px 16px;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;

      pre {
        margin: 0;
      }

      code {
        color: #f2f2f7;
        font-family: var(--ios-font-mono);
        font-size: 12.5px;
        line-height: 1.65;
        white-space: pre;
        word-break: normal;
      }

      .editor-copy {
        position: absolute;
        top: 10px;
        right: 12px;
        color: rgba(255, 255, 255, 0.6);
        cursor: pointer;
        padding: 4px;
        font-size: 14px;
        transition: color 0.16s ease;

        &:hover {
          color: #ffffff;
        }
      }
    }
  }

  .api-doc-intro {
    margin: 0 0 12px;
    color: var(--ios-label-secondary, #48484a);
    font-size: 13px;
    line-height: 1.65;

    code {
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.09));
      color: var(--ios-blue-hover, #0066d6);
      padding: 1px 5px;
      border-radius: 5px;
      font-size: 12px;
      font-family: var(--ios-font-mono);
      word-break: break-all;
    }
  }

  .api-doc-card {
    margin-top: 14px;
    padding: 16px;
    background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    border-radius: 14px;
    max-width: 100%;

    &:first-child {
      margin-top: 0;
    }
  }

  .api-doc-title {
    margin: 16px 0 10px;
    font-size: 14.5px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);

    &:first-child {
      margin-top: 0;
    }
  }

  /* 横向滚动容器，防止多列参数表撑破手机屏幕 */
  .api-doc-table {
    display: flex;
    flex-direction: column;
    gap: 6px;
    width: 100%;
    max-width: 100%;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    padding-bottom: 4px;
  }

  .api-doc-row {
    display: grid;
    gap: 12px;
    padding: 10px 12px;
    border-radius: 10px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.065));
    color: var(--ios-label-secondary, #48484a);
    font-size: 12.5px;
    line-height: 1.6;
    min-width: 560px;

    &.api-doc-row-req {
      grid-template-columns: minmax(120px, 160px) 76px minmax(0, 1fr);
    }

    &.api-doc-row-res {
      grid-template-columns: minmax(130px, 180px) minmax(0, 1.4fr) minmax(100px, 1fr);
    }

    code {
      color: var(--ios-blue-hover, #0066d6);
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.10));
      padding: 1px 6px;
      border-radius: 5px;
      font-family: var(--ios-font-mono);
      font-size: 12px;
      word-break: break-all;
    }

    &.api-doc-head {
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.09));
      color: var(--ios-blue, #007aff);
      font-weight: 600;
    }
  }

  .mini-alert {
    margin-top: 14px;
    border-radius: 12px;
  }

  /* ===== Success Footer ===== */
  .success-footer {
    margin-top: 16px;
    padding: 14px 16px;
    background: rgba(52, 199, 89, 0.08);
    border: 0.5px solid rgba(52, 199, 89, 0.24);
    border-radius: 12px;
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    color: var(--ios-green, #248a3d);
    font-size: 13.5px;
    font-weight: 500;

    .smile-icon {
      font-size: 18px;
      flex-shrink: 0;
    }
  }

  /* ===== FAQ Section ===== */
  .faq-section {
    margin-top: 24px;

    .section-header-centered {
      margin-bottom: 12px;

      .faq-title {
        margin: 0;
        font-size: 18px;
        font-weight: 700;
        color: var(--ios-label-primary, #1c1c1e);
        display: flex;
        align-items: baseline;
        gap: 8px;

        span {
          font-size: 11px;
          font-weight: 600;
          color: var(--ios-label-quaternary, #8e8e93);
          font-family: var(--ios-font-mono);
          letter-spacing: 0.06em;
        }
      }
    }
  }

  .premium-collapse {
    background: transparent;

    /deep/ .ant-collapse-item {
      background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      border-radius: 16px !important;
      box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
      margin-bottom: 10px;
      overflow: hidden;

      .ant-collapse-header {
        padding: 14px 18px 14px 38px;
        font-weight: 600;
        font-size: 14px;
        color: var(--ios-label-primary, #1c1c1e);
      }

      .ant-collapse-content {
        border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
        background: transparent;
      }

      .ant-collapse-content-box {
        padding: 14px 18px;
        color: var(--ios-label-secondary, #48484a);
        font-size: 13px;
        line-height: 1.7;

        p {
          margin: 0;
        }

        code {
          background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
          padding: 1px 5px;
          border-radius: 5px;
          font-family: var(--ios-font-mono);
          font-size: 12px;
          word-break: break-all;
        }
      }
    }
  }

  @media (max-width: 1180px) {
    .content-layout {
      grid-template-columns: minmax(0, 1fr);
    }

    .quickstart-toc {
      position: static;
      order: -1;
    }

    .toc-card {
      padding: 10px 12px;
      border-radius: 14px;
    }

    .toc-eyebrow,
    .toc-title,
    .toc-group-title {
      display: none;
    }

    .toc-groups {
      margin-top: 0;
      display: flex;
      flex-direction: row;
      gap: 6px;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      padding-bottom: 2px;
    }

    .toc-group {
      display: flex;
      flex: 0 0 auto;
      gap: 6px;
    }

    .toc-link {
      width: auto;
      min-width: max-content;
      white-space: nowrap;

      & + .toc-link {
        margin-top: 0;
      }
    }
  }

  @media (max-width: 768px) {
    .hero-section .hero-glass {
      padding: 16px;
      border-radius: 16px;

      .hero-title {
        font-size: 20px;
      }
    }

    .section-card-glass {
      flex-direction: column;
      gap: 12px;
      padding: 16px;
      border-radius: 16px;

      .section-badge {
        width: 34px;
        height: 34px;
        border-radius: 10px;
        font-size: 13px;
      }

      .section-content .section-title {
        font-size: 16.5px;
      }
    }

    .config-display {
      padding: 4px 12px;

      .config-row {
        align-items: flex-start;
        flex-direction: column;
        gap: 6px;

        .config-label {
          width: auto;
        }

        .config-value-group {
          width: 100%;

          .config-code {
            flex: 1;
          }
        }
      }
    }

    .protocol-box {
      padding: 12px;
    }

    .api-doc-card {
      padding: 12px;
    }

    .terminal-block .terminal-body {
      padding: 12px;

      code {
        font-size: 12px;
      }
    }

    .code-editor-block .editor-content {
      padding: 34px 12px 12px;

      code {
        font-size: 12px;
      }
    }
  }
}
</style>

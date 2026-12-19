<template>
  <div class="usage-ranking-page">
    <div class="page-container">
      <!-- 现代化大标题与 Top 3 领奖台区域 -->
      <section class="ranking-hero-section">
        <!-- 梦幻背景流光与水晶皇冠装饰 -->
        <div class="hero-bg-decorations">
          <div class="glow-orb glow-orb-1"></div>
          <div class="glow-orb glow-orb-2"></div>

          <!-- 水晶皇冠与轨道装饰 -->
          <div class="crystal-crown-container">
            <svg class="crystal-crown-svg" viewBox="0 0 220 180" fill="none" xmlns="http://www.w3.org/2000/svg">
              <defs>
                <linearGradient id="crystalFacet1" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stop-color="rgba(255, 255, 255, 0.92)"/>
                  <stop offset="100%" stop-color="rgba(0, 122, 255, 0.14)"/>
                </linearGradient>
                <linearGradient id="crystalFacet2" x1="1" y1="0" x2="0" y2="1">
                  <stop offset="0%" stop-color="rgba(241, 245, 252, 0.85)"/>
                  <stop offset="100%" stop-color="rgba(88, 86, 214, 0.12)"/>
                </linearGradient>
                <linearGradient id="crystalFacet3" x1="0" y1="1" x2="1" y2="0">
                  <stop offset="0%" stop-color="rgba(255, 255, 255, 0.96)"/>
                  <stop offset="100%" stop-color="rgba(0, 122, 255, 0.20)"/>
                </linearGradient>
                <linearGradient id="orbitGrad" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stop-color="rgba(0, 122, 255, 0.36)"/>
                  <stop offset="50%" stop-color="rgba(142, 142, 147, 0.22)"/>
                  <stop offset="100%" stop-color="rgba(0, 122, 255, 0.04)"/>
                </linearGradient>
              </defs>

              <!-- 发光轨道椭圆环 -->
              <g transform="rotate(-15 110 90)">
                <ellipse cx="110" cy="95" rx="80" ry="24" stroke="url(#orbitGrad)" stroke-width="1.5" fill="none" stroke-dasharray="6 4"/>
                <ellipse cx="110" cy="95" rx="96" ry="30" stroke="rgba(0, 122, 255, 0.12)" stroke-width="1" fill="none"/>
                <!-- 轨道星子 -->
                <circle cx="28" cy="92" r="3" fill="rgba(0, 122, 255, 0.35)" />
                <circle cx="188" cy="102" r="3.5" fill="rgba(88, 86, 214, 0.32)" />
                <circle cx="140" cy="120" r="2" fill="rgba(0, 122, 255, 0.28)"/>
                <circle cx="75" cy="74" r="2.5" fill="rgba(142, 142, 147, 0.32)"/>
              </g>

              <!-- 水晶皇冠多棱镜身 -->
              <g class="crystal-body">
                <polygon points="60,110 38,55 75,75 110,32 145,75 182,55 160,110" fill="url(#crystalFacet1)" stroke="rgba(0, 122, 255, 0.20)" stroke-width="1.2"/>
                <polygon points="110,32 75,75 110,95" fill="url(#crystalFacet2)" stroke="rgba(255, 255, 255, 0.9)" stroke-width="1"/>
                <polygon points="110,32 145,75 110,95" fill="url(#crystalFacet3)" stroke="rgba(255, 255, 255, 0.9)" stroke-width="1"/>
                <polygon points="38,55 75,75 60,110" fill="url(#crystalFacet2)" stroke="rgba(255, 255, 255, 0.8)" stroke-width="1"/>
                <polygon points="182,55 145,75 160,110" fill="url(#crystalFacet1)" stroke="rgba(255, 255, 255, 0.8)" stroke-width="1"/>
                <polygon points="75,75 110,95 145,75 110,110" fill="url(#crystalFacet3)" stroke="rgba(255, 255, 255, 0.95)" stroke-width="1"/>
                <polygon points="60,110 110,110 110,95 75,75" fill="url(#crystalFacet1)"/>
                <polygon points="160,110 110,110 110,95 145,75" fill="url(#crystalFacet2)"/>

                <!-- 底部水晶基座弧带 -->
                <path d="M56 112 C75 125, 145 125, 164 112 L160 119 C142 131, 78 131, 60 119 Z" fill="url(#crystalFacet3)" stroke="rgba(0, 122, 255, 0.16)" stroke-width="1"/>

                <!-- 顶端水晶晶球 -->
                <circle cx="38" cy="55" r="3.5" fill="rgba(0, 122, 255, 0.30)" />
                <circle cx="75" cy="75" r="2.5" fill="rgba(88, 86, 214, 0.28)"/>
                <circle cx="110" cy="32" r="4.5" fill="rgba(0, 122, 255, 0.36)" />
                <circle cx="145" cy="75" r="2.5" fill="rgba(88, 86, 214, 0.28)"/>
                <circle cx="182" cy="55" r="3.5" fill="rgba(0, 122, 255, 0.30)" />
              </g>
            </svg>
            <div class="crystal-slogan">SHOP MORE EXCITING TOMORROW</div>
          </div>
        </div>

        <div class="hero-content">
          <!-- 头部信息栏 -->
          <div class="hero-header">
            <div class="header-left">
              <!-- 顶部微标 -->
              <div class="mini-brand">
                <svg class="brand-crown-icon" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M5 16L3 5L8.5 10L12 4L15.5 10L21 5L19 16H5M19 19C19 19.6 18.6 20 18 20H6C5.4 20 5 19.6 5 19V18H19V19Z"/>
                </svg>
                <span>消费创造精彩</span>
              </div>
              <h1 class="hero-title">{{ rankingTitle }} <span class="top10-highlight">Top 10</span></h1>
              <p class="hero-subtitle">按{{ rankingRangeLabel }}美元消费实时更新</p>

              <!-- 实时更新提示胶囊 -->
              <div class="live-status-capsule" @click="handleManualRefresh" :title="'点击手动刷新'">
                <span class="live-dot"></span>
                <span class="live-text">数据每分钟更新一次</span>
                <a-icon type="sync" :spin="loading" class="refresh-indicator" />
              </div>
            </div>

            <!-- 右侧时间切换按钮组 -->
            <div class="header-right">
              <div class="glass-pill-switcher">
                <button
                  type="button"
                  class="pill-switcher-item"
                  :class="{ active: days === 1 }"
                  @click="handleTimeChange(1)"
                >
                  今日
                </button>
                <button
                  type="button"
                  class="pill-switcher-item"
                  :class="{ active: days === 7 }"
                  @click="handleTimeChange(7)"
                >
                  近 7 天
                </button>
                <button
                  type="button"
                  class="pill-switcher-item"
                  :class="{ active: days === 30 }"
                  @click="handleTimeChange(30)"
                >
                  近 30 天
                </button>
              </div>
            </div>
          </div>

          <!-- Top 3 领奖台区域 -->
          <div class="podium-container" v-if="ranking.length > 0">
            <!-- 第二名 (左侧 - 亚军) -->
            <div
              v-if="ranking[1]"
              class="podium-card-wrapper rank-2"
              @click="showDetail(ranking[1], 2)"
              title="点击查看消费明细"
            >
              <!-- 银色皇冠 -->
              <div class="crown-box">
                <svg class="crown-svg silver" viewBox="0 0 80 56" fill="none">
                  <defs>
                    <linearGradient id="silverCrown" x1="0" y1="0" x2="1" y2="1">
                      <stop offset="0%" stop-color="#ffffff"/>
                      <stop offset="35%" stop-color="#cbd5e1"/>
                      <stop offset="70%" stop-color="#94a3b8"/>
                      <stop offset="100%" stop-color="#64748b"/>
                    </linearGradient>
                    <linearGradient id="silverBadge" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stop-color="#f8fafc"/>
                      <stop offset="100%" stop-color="#94a3b8"/>
                    </linearGradient>
                  </defs>
                  <path d="M12 44L6 18L24 28L40 8L56 28L74 18L68 44H12Z" fill="url(#silverCrown)" />
                  <path d="M10 44C10 44 24 49 40 49C56 49 70 44 70 44L68 49C68 49 55 54 40 54C25 54 12 49 12 49L10 44Z" fill="#475569"/>
                  <path d="M10 42C10 42 24 46 40 46C56 46 70 42 70 42L69 45C69 45 55 49 40 49C25 49 11 45 11 45L10 42Z" fill="#e2e8f0"/>
                  <circle cx="6" cy="18" r="3.5" fill="#f8fafc"/>
                  <circle cx="24" cy="27" r="3.5" fill="#f8fafc"/>
                  <circle cx="40" cy="8" r="4.5" fill="#ffffff"/>
                  <circle cx="56" cy="27" r="3.5" fill="#f8fafc"/>
                  <circle cx="74" cy="18" r="3.5" fill="#f8fafc"/>
                  <circle cx="40" cy="36" r="10" fill="url(#silverBadge)" stroke="#64748b" stroke-width="1.5"/>
                  <text x="40" y="41" text-anchor="middle" fill="#334155" font-size="13" font-weight="900" font-family="system-ui, sans-serif">2</text>
                </svg>
              </div>

              <!-- 玻璃拟态立柱卡片 -->
              <div class="podium-glass-card silver-glass">
                <div class="avatar-holder silver-holder">
                  <a-avatar v-if="ranking[1].avatar" :src="ranking[1].avatar" :size="64" />
                  <div v-else class="inner-avatar-letter">
                    {{ (ranking[1].username || '?').charAt(0).toUpperCase() }}
                  </div>
                </div>
                <div class="user-display-name" :title="ranking[1].username">{{ ranking[1].username }}</div>
                <div class="cost-capsule silver-cost">
                  ${{ formatCurrency(ranking[1].total_cost) }}
                </div>
                <div class="cost-label">{{ rankingRangeLabel }}消费金额</div>
              </div>
            </div>

            <!-- 若无第2名显示虚位以待 -->
            <div v-else-if="ranking[0]" class="podium-card-wrapper rank-2 is-placeholder">
              <div class="crown-box placeholder-crown">
                <svg class="crown-svg silver opacity-50" viewBox="0 0 80 56" fill="none">
                  <path d="M12 44L6 18L24 28L40 8L56 28L74 18L68 44H12Z" fill="rgba(255,255,255,0.4)" />
                  <circle cx="40" cy="36" r="10" fill="rgba(255,255,255,0.5)"/>
                  <text x="40" y="41" text-anchor="middle" fill="#94a3b8" font-size="13" font-weight="900">2</text>
                </svg>
              </div>
              <div class="podium-glass-card silver-glass placeholder-glass">
                <div class="avatar-holder silver-holder placeholder-avatar">
                  <div class="inner-avatar-letter opacity-70">2</div>
                </div>
                <div class="user-display-name placeholder-name">虚位以待</div>
                <div class="cost-capsule silver-cost placeholder-cost">$0.00</div>
                <div class="cost-label">待冲击</div>
              </div>
            </div>

            <!-- 第一名 (居中 - 冠军) -->
            <div
              v-if="ranking[0]"
              class="podium-card-wrapper rank-1"
              @click="showDetail(ranking[0], 1)"
              title="点击查看消费明细"
            >
              <!-- 金色大皇冠 -->
              <div class="crown-box gold-crown-box">
                <svg class="crown-svg gold" viewBox="0 0 84 60" fill="none">
                  <defs>
                    <linearGradient id="goldCrown" x1="0" y1="0" x2="1" y2="1">
                      <stop offset="0%" stop-color="#fff275"/>
                      <stop offset="35%" stop-color="#fbbf24"/>
                      <stop offset="70%" stop-color="#f59e0b"/>
                      <stop offset="100%" stop-color="#d97706"/>
                    </linearGradient>
                    <linearGradient id="goldBadge" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stop-color="#fffdf0"/>
                      <stop offset="100%" stop-color="#f59e0b"/>
                    </linearGradient>
                  </defs>
                  <path d="M12 46L6 18L25 29L42 7L59 29L78 18L72 46H12Z" fill="url(#goldCrown)" />
                  <path d="M10 46C10 46 25 51 42 51C59 51 74 46 74 46L72 52C72 52 58 57 42 57C26 57 12 52 12 52L10 46Z" fill="#b45309"/>
                  <path d="M10 44C10 44 25 48 42 48C59 48 74 44 74 44L73 47C73 47 58 51 42 51C26 51 11 47 11 47L10 44Z" fill="#fef08a"/>
                  <circle cx="6" cy="18" r="4" fill="#fef08a"/>
                  <circle cx="25" cy="28" r="4" fill="#fef08a"/>
                  <circle cx="42" cy="7" r="5" fill="#fffbeb"/>
                  <circle cx="59" cy="28" r="4" fill="#fef08a"/>
                  <circle cx="78" cy="18" r="4" fill="#fef08a"/>
                  <circle cx="42" cy="38" r="11" fill="url(#goldBadge)" stroke="#d97706" stroke-width="1.8"/>
                  <text x="42" y="43" text-anchor="middle" fill="#78350f" font-size="14" font-weight="900" font-family="system-ui, sans-serif">1</text>
                </svg>
              </div>

              <!-- 冠军高光玻璃立柱卡片 -->
              <div class="podium-glass-card gold-glass">
                <div class="avatar-holder gold-holder">
                  <a-avatar v-if="ranking[0].avatar" :src="ranking[0].avatar" :size="74" />
                  <div v-else class="inner-avatar-letter gold-letter">
                    1
                  </div>
                </div>
                <div class="user-display-name gold-name" :title="ranking[0].username">{{ ranking[0].username }}</div>
                <div class="cost-capsule gold-cost">
                  ${{ formatCurrency(ranking[0].total_cost) }}
                </div>
                <div class="cost-label">{{ rankingRangeLabel }}消费金额</div>
              </div>
            </div>

            <!-- 第三名 (右侧 - 季军) -->
            <div
              v-if="ranking[2]"
              class="podium-card-wrapper rank-3"
              @click="showDetail(ranking[2], 3)"
              title="点击查看消费明细"
            >
              <!-- 玫瑰金/古铜皇冠 -->
              <div class="crown-box">
                <svg class="crown-svg bronze" viewBox="0 0 80 56" fill="none">
                  <defs>
                    <linearGradient id="bronzeCrown" x1="0" y1="0" x2="1" y2="1">
                      <stop offset="0%" stop-color="#fed7aa"/>
                      <stop offset="35%" stop-color="#fb923c"/>
                      <stop offset="70%" stop-color="#ea580c"/>
                      <stop offset="100%" stop-color="#9a3412"/>
                    </linearGradient>
                    <linearGradient id="bronzeBadge" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stop-color="#ffedd5"/>
                      <stop offset="100%" stop-color="#ea580c"/>
                    </linearGradient>
                  </defs>
                  <path d="M12 44L6 18L24 28L40 8L56 28L74 18L68 44H12Z" fill="url(#bronzeCrown)" />
                  <path d="M10 44C10 44 24 49 40 49C56 49 70 44 70 44L68 49C68 49 55 54 40 54C25 54 12 49 12 49L10 44Z" fill="#7c2d12"/>
                  <path d="M10 42C10 42 24 46 40 46C56 46 70 42 70 42L69 45C69 45 55 49 40 49C25 49 11 45 11 45L10 42Z" fill="#ffedd5"/>
                  <circle cx="6" cy="18" r="3.5" fill="#ffedd5"/>
                  <circle cx="24" cy="27" r="3.5" fill="#ffedd5"/>
                  <circle cx="40" cy="8" r="4.5" fill="#fff7ed"/>
                  <circle cx="56" cy="27" r="3.5" fill="#ffedd5"/>
                  <circle cx="74" cy="18" r="3.5" fill="#ffedd5"/>
                  <circle cx="40" cy="36" r="10" fill="url(#bronzeBadge)" stroke="#c2410c" stroke-width="1.5"/>
                  <text x="40" y="41" text-anchor="middle" fill="#7c2d12" font-size="13" font-weight="900" font-family="system-ui, sans-serif">3</text>
                </svg>
              </div>

              <!-- 玻璃拟态立柱卡片 -->
              <div class="podium-glass-card bronze-glass">
                <div class="avatar-holder bronze-holder">
                  <a-avatar v-if="ranking[2].avatar" :src="ranking[2].avatar" :size="64" />
                  <div v-else class="inner-avatar-letter">
                    {{ (ranking[2].username || '?').charAt(0).toUpperCase() }}
                  </div>
                </div>
                <div class="user-display-name" :title="ranking[2].username">{{ ranking[2].username }}</div>
                <div class="cost-capsule bronze-cost">
                  ${{ formatCurrency(ranking[2].total_cost) }}
                </div>
                <div class="cost-label">{{ rankingRangeLabel }}消费金额</div>
              </div>
            </div>

            <!-- 若无第3名显示虚位以待 -->
            <div v-else-if="ranking[0]" class="podium-card-wrapper rank-3 is-placeholder">
              <div class="crown-box placeholder-crown">
                <svg class="crown-svg bronze opacity-50" viewBox="0 0 80 56" fill="none">
                  <path d="M12 44L6 18L24 28L40 8L56 28L74 18L68 44H12Z" fill="rgba(255,255,255,0.4)" />
                  <circle cx="40" cy="36" r="10" fill="rgba(255,255,255,0.5)"/>
                  <text x="40" y="41" text-anchor="middle" fill="#94a3b8" font-size="13" font-weight="900">3</text>
                </svg>
              </div>
              <div class="podium-glass-card bronze-glass placeholder-glass">
                <div class="avatar-holder bronze-holder placeholder-avatar">
                  <div class="inner-avatar-letter opacity-70">3</div>
                </div>
                <div class="user-display-name placeholder-name">虚位以待</div>
                <div class="cost-capsule bronze-cost placeholder-cost">$0.00</div>
                <div class="cost-label">待冲击</div>
              </div>
            </div>
          </div>

          <!-- 完全无数据占位 -->
          <div v-else-if="!loading" class="podium-empty-box">
            <p>暂无排行数据</p>
          </div>
        </div>
      </section>

      <!-- 下半部分：排行榜 4 - 10 列表区域 -->
      <a-spin :spinning="loading">
        <section class="ranking-board-section">
          <div class="ranking-board-card">
            <!-- 列表表头 -->
            <div class="board-table-header">
              <div class="col-head-rank">
                <svg class="bar-chart-icon" viewBox="0 0 24 24" fill="none">
                  <path d="M4 19h16v2H4v-2zM7 10h3v7H7v-7zm5-6h3v13h-3V4zm5 3h3v10h-3V7z" fill="currentColor"/>
                </svg>
                <span>排行榜 4 - 10</span>
              </div>
              <div class="col-head-user">用户</div>
              <div class="col-head-cost">{{ rankingRangeLabel }}消费（USD）</div>
            </div>

            <!-- 列表行 (4 - 10) -->
            <div class="board-table-body" v-if="ranking.length > 3">
              <div
                v-for="(item, index) in ranking.slice(3, 10)"
                :key="item.user_id || index"
                class="board-row-item"
                @click="showDetail(item, index + 4)"
              >
                <!-- 序号 04, 05... -->
                <div class="row-rank-num">
                  {{ String(index + 4).padStart(2, '0') }}
                </div>

                <!-- 头像 -->
                <div class="row-avatar">
                  <a-avatar v-if="item.avatar" :src="item.avatar" :size="42" />
                  <div v-else class="letter-avatar-circle">
                    {{ (item.username || '?').charAt(0).toUpperCase() }}
                  </div>
                </div>

                <!-- 用户基本信息 -->
                <div class="row-user-details">
                  <div class="user-line-top">
                    <span class="user-name-text" :title="item.username">{{ item.username }}</span>
                    <span class="role-pill" :class="item.role === 'admin' ? 'role-admin' : 'role-user'">
                      {{ item.role === 'admin' ? '管理员' : '用户' }}
                    </span>
                  </div>
                  <div class="user-line-sub">
                    请求次数: {{ formatNumber(item.request_count) }}
                  </div>
                </div>

                <!-- 消费金额 -->
                <div class="row-cost-val">
                  ${{ formatCurrency(item.total_cost) }}
                </div>

                <!-- 箭头 -->
                <div class="row-arrow">
                  <a-icon type="right" />
                </div>
              </div>
            </div>

            <!-- 若无 4 - 10 名数据 -->
            <div v-else-if="!loading" class="board-no-data">
              <a-empty description="暂无 4 - 10 名排行数据" />
            </div>

            <!-- 底部激励横幅 Banner -->
            <div class="cheer-banner">
              <div class="banner-left">
                <div class="trophy-circle">
                  <svg class="trophy-svg" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M19 5h-2V3H7v2H5c-1.1 0-2 .9-2 2v1c0 2.55 1.92 4.63 4.39 4.94A5.01 5.01 0 0 0 11 15.9V19H7v2h10v-2h-4v-3.1c1.87-.41 3.32-1.89 3.61-3.96C19.08 11.63 21 9.55 21 8V7c0-1.1-.9-2-2-2zM5 8V7h2v3.82C5.84 10.4 5 9.3 5 8zm14 0c0 1.3-.84 2.4-2 2.82V7h2v1z"/>
                  </svg>
                </div>
                <div class="banner-info">
                  <div class="banner-title">感谢每一位用户的支持</div>
                  <div class="banner-subtitle">你的每一次消费，都在让社区变得更好</div>
                </div>
              </div>
              <div class="banner-right">
                <button type="button" class="cheer-action-btn" @click="handleCheerAction">
                  <span class="btn-up-icon">↗</span>
                  <span class="btn-text">继续加油，冲击榜单！</span>
                  <a-icon type="right" class="btn-right-icon" />
                </button>
              </div>
            </div>
          </div>
        </section>
      </a-spin>

      <!-- 用户详情弹窗 Modal -->
      <a-modal
        v-model="detailModalVisible"
        :title="null"
        :footer="null"
        width="440px"
        centered
        :maskClosable="true"
        wrapClassName="ranking-detail-modal"
      >
        <div class="detail-modal-body" v-if="selectedUser">
          <div class="detail-top-card">
            <div class="detail-rank-badge" :class="'rank-badge-' + selectedUserRank">
              第 {{ selectedUserRank }} 名
            </div>
            <div class="detail-avatar-box">
              <a-avatar v-if="selectedUser.avatar" :src="selectedUser.avatar" :size="64" />
              <div v-else class="detail-letter-avatar">
                {{ (selectedUser.username || '?').charAt(0).toUpperCase() }}
              </div>
            </div>
            <div class="detail-username">{{ selectedUser.username }}</div>
            <div class="detail-role-tag">
              <span :class="selectedUser.role === 'admin' ? 'tag-admin' : 'tag-user'">
                {{ selectedUser.role === 'admin' ? '平台管理员' : '普通用户' }}
              </span>
            </div>
          </div>

          <div class="detail-metrics-grid">
            <div class="metric-card">
              <div class="metric-label">{{ rankingRangeLabel }}消费金额</div>
              <div class="metric-value highlight">${{ formatCurrency(selectedUser.total_cost) }}</div>
            </div>
            <div class="metric-card">
              <div class="metric-label">调用请求次数</div>
              <div class="metric-value">{{ formatNumber(selectedUser.request_count) }} 次</div>
            </div>
            <div class="metric-card">
              <div class="metric-label">消耗 Tokens</div>
              <div class="metric-value">{{ formatNumber(selectedUser.total_tokens) }}</div>
            </div>
            <div class="metric-card">
              <div class="metric-label">最近调用时间</div>
              <div class="metric-value small">{{ formatTime(selectedUser.last_used_at) }}</div>
            </div>
          </div>

          <!-- 管理员快捷操作 -->
          <div class="detail-admin-actions" v-if="isAdminRoute">
            <a-button type="primary" block @click="navigateToUserLogs">
              查看该用户调用日志
            </a-button>
          </div>
        </div>
      </a-modal>
    </div>
  </div>
</template>

<script>
import { getTokenRanking } from '@/api/user'

export default {
  name: 'UsageRanking',
  data() {
    return {
      loading: false,
      days: 1,
      ranking: [],
      rankingRequestSeq: 0,
      refreshTimer: null,
      detailModalVisible: false,
      selectedUser: null,
      selectedUserRank: 1
    }
  },
  computed: {
    isAdminRoute() {
      return this.$route && this.$route.path && this.$route.path.startsWith('/admin')
    },
    rankingRangeLabel() {
      const labels = {
        1: '今日',
        7: '近 7 天',
        30: '近 30 天'
      }
      return labels[this.days] || `近 ${this.days} 天`
    },
    rankingTitle() {
      return `${this.rankingRangeLabel}排行榜`
    }
  },
  mounted() {
    this.fetchRanking()
    // 每 60 秒静默更新一次排行榜数据
    this.refreshTimer = setInterval(() => {
      this.fetchRanking(false)
    }, 60000)
  },
  beforeDestroy() {
    if (this.refreshTimer) {
      clearInterval(this.refreshTimer)
      this.refreshTimer = null
    }
  },
  methods: {
    formatNumber(value) {
      return Number(value || 0).toLocaleString()
    },
    formatCurrency(value) {
      const amount = Number(value || 0)
      if (!Number.isFinite(amount)) return '0.00'
      if (amount >= 100) return amount.toFixed(2)
      if (amount >= 0.001) return amount.toFixed(3)
      return amount.toFixed(4)
    },
    formatTime(timeStr) {
      if (!timeStr) return '无记录'
      try {
        const date = new Date(timeStr)
        if (isNaN(date.getTime())) return timeStr
        const month = String(date.getMonth() + 1).padStart(2, '0')
        const day = String(date.getDate()).padStart(2, '0')
        const hours = String(date.getHours()).padStart(2, '0')
        const minutes = String(date.getMinutes()).padStart(2, '0')
        return `${month}-${day} ${hours}:${minutes}`
      } catch (e) {
        return timeStr
      }
    },
    handleTimeChange(val) {
      if (this.days === val) return
      this.days = val
      this.fetchRanking(true)
    },
    handleManualRefresh() {
      this.fetchRanking(true)
      this.$message.success('已刷新实时排行数据')
    },
    showDetail(user, rank) {
      this.selectedUser = user
      this.selectedUserRank = rank
      this.detailModalVisible = true
    },
    navigateToUserLogs() {
      this.detailModalVisible = false
      if (this.selectedUser && this.selectedUser.user_id) {
        this.$router.push({
          path: '/admin/logs',
          query: { userId: this.selectedUser.user_id }
        }).catch(() => {})
      }
    },
    handleCheerAction() {
      if (this.isAdminRoute) {
        this.$message.info('当前为管理员视角，实时排行榜已就绪')
        this.fetchRanking(true)
      } else {
        // 普通用户跳转至充值中心提升消费
        this.$router.push('/user/recharge').catch(() => {
          this.$router.push('/user/redemption').catch(() => {})
        })
      }
    },
    async fetchRanking(showSpinner = true) {
      const requestSeq = ++this.rankingRequestSeq
      const requestedDays = this.days
      if (showSpinner) {
        this.loading = true
      }
      try {
        const res = await getTokenRanking({ days: requestedDays, limit: 10 })
        if (requestSeq !== this.rankingRequestSeq || requestedDays !== this.days) return
        const data = res.data || {}
        this.ranking = data.ranking || []
      } catch (err) {
        if (requestSeq === this.rankingRequestSeq && showSpinner) {
          this.$message.error('无法加载使用排行')
        }
      } finally {
        if (requestSeq === this.rankingRequestSeq) {
          this.loading = false
        }
      }
    }
  }
}
</script>

<style lang="less" scoped>
.usage-ranking-page {
  padding: 0 0 16px;
  background: transparent;
  overflow-x: hidden;

  .page-container {
    max-width: 820px;
    margin: 0 auto;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  /* 顶部 Hero 与 Top 3 领奖台：通透白瓷光学毛玻璃（0 backdrop-filter） */
  .ranking-hero-section {
    position: relative;
    border-radius: 20px;
    background:
      radial-gradient(ellipse 68% 60% at 8% 0%, rgba(0, 122, 255, 0.10) 0%, transparent 62%),
      radial-gradient(ellipse 56% 52% at 92% 4%, rgba(88, 86, 214, 0.08) 0%, transparent 60%),
      radial-gradient(ellipse 62% 50% at 50% 100%, rgba(255, 193, 7, 0.05) 0%, transparent 68%),
      var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    color: var(--ios-label-primary, #1c1c1e);
    padding: 26px 26px 24px;
    overflow: hidden;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);

    .hero-bg-decorations {
      position: absolute;
      top: 0;
      right: 0;
      bottom: 0;
      left: 0;
      pointer-events: none;
      overflow: hidden;
      z-index: 0;

      .glow-orb {
        display: none;
      }

      /* 柔和水晶皇冠水印：居中偏上，绝不遮挡两侧标题与分段切换器 */
      .crystal-crown-container {
        position: absolute;
        top: 10px;
        left: 50%;
        transform: translateX(-50%);
        width: 148px;
        display: flex;
        flex-direction: column;
        align-items: center;
        opacity: 0.42;

        .crystal-crown-svg {
          width: 100%;
          height: auto;
          display: block;
        }

        .crystal-slogan {
          font-size: 8px;
          font-weight: 600;
          color: var(--ios-label-quaternary, #8e8e93);
          letter-spacing: 1.4px;
          text-align: center;
          margin-top: 2px;
          width: 140px;
          line-height: 1.25;
          text-transform: uppercase;
        }
      }
    }

    .hero-content {
      position: relative;
      z-index: 2;
    }

    /* 头部排版 */
    .hero-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      flex-wrap: wrap;
      gap: 14px 16px;
      margin-bottom: 24px;
    }

    .header-left {
      min-width: 0;

      .mini-brand {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 12px;
        font-weight: 600;
        color: var(--ios-blue, #007aff);
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        padding: 3px 10px;
        border-radius: 999px;
        margin-bottom: 10px;
        letter-spacing: 0.2px;

        .brand-crown-icon {
          width: 13px;
          height: 13px;
          fill: var(--ios-blue, #007aff);
        }
      }

      .hero-title {
        font-size: 26px;
        font-weight: 700;
        color: var(--ios-label-primary, #1c1c1e);
        margin: 0;
        line-height: 1.2;
        letter-spacing: -0.025em;

        .top10-highlight {
          display: inline-block;
          font-size: 26px;
          font-weight: 800;
          color: var(--ios-blue, #007aff);
          letter-spacing: -0.02em;
          margin-left: 4px;
        }
      }

      .hero-subtitle {
        font-size: 13px;
        color: var(--ios-label-tertiary, #6e6e73);
        margin: 6px 0 12px;
      }

      /* 实时更新状态胶囊（静态低开销，0 backdrop-filter、0 无限动画） */
      .live-status-capsule {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
        border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
        padding: 4px 11px;
        border-radius: 999px;
        cursor: pointer;
        transition: background-color 0.16s ease, border-color 0.16s ease, transform 0.12s ease;

        &:hover {
          background: rgba(118, 118, 128, 0.14);
          border-color: var(--ios-hairline-strong, rgba(60, 60, 67, 0.16));
        }

        &:active {
          transform: scale(0.98);
        }

        .live-dot {
          width: 7px;
          height: 7px;
          background: var(--ios-green-dot, #34c759);
          border-radius: 50%;
          box-shadow: 0 0 0 3px var(--ios-green-tint, rgba(52, 199, 89, 0.12));
          flex-shrink: 0;
        }

        .live-text {
          font-size: 11.5px;
          color: var(--ios-label-secondary, #48484a);
          font-weight: 500;
        }

        .refresh-indicator {
          font-size: 11px;
          color: var(--ios-label-tertiary, #6e6e73);
        }
      }
    }

    /* 右侧 iOS 原生分段切换器（0 backdrop-filter） */
    .header-right {
      flex-shrink: 0;

      .glass-pill-switcher {
        display: inline-flex;
        align-items: center;
        background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
        padding: 3px;
        border-radius: 11px;
        border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.08));

        .pill-switcher-item {
          border: none;
          background: transparent;
          color: var(--ios-label-secondary, #48484a);
          font-size: 13px;
          font-weight: 500;
          padding: 6px 14px;
          border-radius: 8px;
          cursor: pointer;
          white-space: nowrap;
          transition: background-color 0.16s ease, color 0.16s ease, box-shadow 0.16s ease;
          outline: none;

          &:hover:not(.active) {
            color: var(--ios-label-primary, #1c1c1e);
          }

          &.active {
            background: var(--ios-card-solid, #ffffff);
            color: var(--ios-label-primary, #1c1c1e);
            font-weight: 600;
            box-shadow: var(--ios-shadow-thumb);
          }
        }
      }
    }

    /* 领奖台区域 (Podium)：通过内边距与高度营造台阶层次，无负外边距重叠 */
    .podium-container {
      display: flex;
      justify-content: center;
      align-items: flex-end;
      gap: 14px;
      margin-top: 8px;
      padding: 0;
    }

    .podium-empty-box {
      text-align: center;
      padding: 36px 0 24px;
      color: var(--ios-label-tertiary, #6e6e73);
      font-size: 14px;
    }

    .podium-card-wrapper {
      display: flex;
      flex-direction: column;
      align-items: center;
      min-width: 0;
      cursor: pointer;
      transition: transform 0.18s ease;

      &:hover {
        transform: translateY(-3px);
      }

      &.is-placeholder {
        cursor: default;
        opacity: 0.72;

        &:hover {
          transform: none;
        }
      }

      &.rank-2 {
        order: 1;
        flex: 1 1 0;
        max-width: 232px;
      }

      &.rank-1 {
        order: 2;
        flex: 1.16 1 0;
        max-width: 264px;
        z-index: 2;
      }

      &.rank-3 {
        order: 3;
        flex: 1 1 0;
        max-width: 232px;
      }

      /* 皇冠盒子：置于卡片正上方留呼吸间距，杜绝负外边距压盖头像 */
      .crown-box {
        margin-bottom: 6px;
        flex-shrink: 0;

        .crown-svg {
          width: 46px;
          height: auto;
          display: block;
        }

        &.gold-crown-box {
          margin-bottom: 8px;

          .crown-svg {
            width: 56px;
          }
        }
      }

      /* 通透白瓷领奖台卡片（0 backdrop-filter） */
      .podium-glass-card {
        width: 100%;
        min-width: 0;
        background: rgba(255, 255, 255, 0.88);
        border-radius: 18px;
        padding: 20px 12px 16px;
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
        box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
        border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
        position: relative;

        &.silver-glass {
          background: linear-gradient(180deg, rgba(242, 246, 252, 0.96) 0%, rgba(255, 255, 255, 0.88) 100%);
          border-color: rgba(100, 116, 139, 0.22);
          min-height: 176px;
          justify-content: center;
        }

        &.gold-glass {
          padding: 26px 14px 22px;
          min-height: 204px;
          justify-content: center;
          border-radius: 20px;
          background: linear-gradient(180deg, rgba(255, 250, 235, 0.98) 0%, rgba(255, 255, 255, 0.94) 100%);
          border: 1px solid rgba(217, 154, 15, 0.30);
          box-shadow: 0 10px 24px -14px rgba(180, 120, 10, 0.24), var(--ios-specular-top);
        }

        &.bronze-glass {
          background: linear-gradient(180deg, rgba(253, 246, 240, 0.96) 0%, rgba(255, 255, 255, 0.88) 100%);
          border-color: rgba(194, 109, 45, 0.22);
          min-height: 176px;
          justify-content: center;
        }

        &.placeholder-glass {
          border-style: dashed;
          border-color: var(--ios-hairline-strong, rgba(60, 60, 67, 0.16));
          background: rgba(248, 250, 252, 0.72);
          box-shadow: none;
        }

        .avatar-holder {
          width: 56px;
          height: 56px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          margin-bottom: 10px;
          border: 2.5px solid #ffffff;
          overflow: hidden;
          flex-shrink: 0;
          box-shadow: 0 4px 12px -4px rgba(15, 23, 42, 0.16);

          /deep/ .ant-avatar {
            width: 100% !important;
            height: 100% !important;
            line-height: 1 !important;
            display: flex;
            align-items: center;
            justify-content: center;
          }

          &.silver-holder {
            background: linear-gradient(135deg, #cbd5e1 0%, #64748b 100%);
          }

          &.gold-holder {
            width: 68px;
            height: 68px;
            background: linear-gradient(135deg, #fbbf24 0%, #d97706 100%);
            border-width: 3px;
            box-shadow: 0 6px 16px -6px rgba(217, 119, 6, 0.42);
          }

          &.bronze-holder {
            background: linear-gradient(135deg, #f3b587 0%, #c2612c 100%);
          }

          &.placeholder-avatar {
            opacity: 0.65;
          }

          .inner-avatar-letter {
            font-size: 22px;
            font-weight: 700;
            color: #ffffff;
            line-height: 1;

            &.gold-letter {
              font-size: 28px;
            }
          }
        }

        .user-display-name {
          font-size: 14px;
          font-weight: 600;
          color: var(--ios-label-primary, #1c1c1e);
          width: 100%;
          max-width: 100%;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
          margin-bottom: 8px;
          line-height: 1.3;

          &.gold-name {
            font-size: 15px;
            font-weight: 700;
          }

          &.placeholder-name {
            color: var(--ios-label-tertiary, #6e6e73);
          }
        }

        /* 消费金额药丸（等宽数字防抖动） */
        .cost-capsule {
          max-width: 100%;
          overflow: hidden;
          text-overflow: ellipsis;
          border-radius: 999px;
          padding: 3px 11px;
          font-family: var(--ios-font-mono);
          font-variant-numeric: tabular-nums;
          font-size: 14px;
          font-weight: 700;
          letter-spacing: -0.02em;
          margin-bottom: 5px;
          white-space: nowrap;

          &.silver-cost {
            background: rgba(100, 116, 139, 0.11);
            color: #3b4b61;
          }

          &.gold-cost {
            background: rgba(255, 193, 7, 0.16);
            color: #9a5b00;
            font-size: 16px;
            padding: 4px 13px;
          }

          &.bronze-cost {
            background: rgba(205, 110, 45, 0.12);
            color: #9a4514;
          }

          &.placeholder-cost {
            opacity: 0.7;
          }
        }

        .cost-label {
          font-size: 11px;
          color: var(--ios-label-quaternary, #8e8e93);
          font-weight: 500;
          line-height: 1.3;
        }
      }
    }
  }

  /* 下半部分：4-10名列表卡片（正常文档流 16px 间距，无负外边距） */
  .ranking-board-section {
    position: relative;
    margin-top: 0;
    padding: 0;
  }

  .ranking-board-card {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    padding: 18px 20px 18px;
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));

    /* 列表表头 */
    .board-table-header {
      display: grid;
      grid-template-columns: 120px minmax(0, 1fr) auto;
      align-items: center;
      gap: 12px;
      padding: 0 6px 12px;
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));

      .col-head-rank {
        display: flex;
        align-items: center;
        gap: 7px;
        font-size: 14.5px;
        font-weight: 600;
        color: var(--ios-label-primary, #1c1c1e);
        white-space: nowrap;

        .bar-chart-icon {
          width: 17px;
          height: 17px;
          color: var(--ios-blue, #007aff);
          flex-shrink: 0;
        }
      }

      .col-head-user {
        font-size: 12px;
        color: var(--ios-label-quaternary, #8e8e93);
        font-weight: 500;
      }

      .col-head-cost {
        text-align: right;
        font-size: 12px;
        color: var(--ios-label-quaternary, #8e8e93);
        font-weight: 500;
        padding-right: 18px;
        white-space: nowrap;
      }
    }

    /* 列表项 */
    .board-table-body {
      display: flex;
      flex-direction: column;
    }

    .board-row-item {
      display: flex;
      align-items: center;
      padding: 12px 6px;
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      cursor: pointer;
      transition: background-color 0.15s ease;
      border-radius: 10px;

      &:last-child {
        border-bottom: none;
      }

      &:hover {
        background: var(--ios-hover-bg, rgba(118, 118, 128, 0.065));

        .row-arrow {
          color: var(--ios-blue, #007aff);
          transform: translateX(2px);
        }
      }

      .row-rank-num {
        width: 32px;
        flex-shrink: 0;
        font-size: 14px;
        font-weight: 700;
        color: var(--ios-label-quaternary, #8e8e93);
        font-family: var(--ios-font-mono);
        font-variant-numeric: tabular-nums;
      }

      .row-avatar {
        width: 38px;
        height: 38px;
        flex-shrink: 0;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 50%;
        overflow: hidden;

        /deep/ .ant-avatar {
          width: 38px !important;
          height: 38px !important;
          line-height: 38px !important;
        }

        .letter-avatar-circle {
          width: 38px;
          height: 38px;
          border-radius: 50%;
          background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.12));
          color: var(--ios-label-secondary, #48484a);
          font-weight: 600;
          font-size: 14px;
          display: flex;
          align-items: center;
          justify-content: center;
        }
      }

      .row-user-details {
        flex: 1;
        padding: 0 12px;
        min-width: 0;

        .user-line-top {
          display: flex;
          align-items: center;
          gap: 6px;
          min-width: 0;

          .user-name-text {
            font-size: 14.5px;
            font-weight: 600;
            color: var(--ios-label-primary, #1c1c1e);
            min-width: 0;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
          }

          .role-pill {
            font-size: 11px;
            font-weight: 500;
            padding: 1px 7px;
            border-radius: 999px;
            line-height: 1.45;
            flex-shrink: 0;

            &.role-user {
              background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
              color: var(--ios-blue, #007aff);
            }

            &.role-admin {
              background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
              color: var(--ios-indigo, #5856d6);
            }
          }
        }

        .user-line-sub {
          font-size: 12px;
          color: var(--ios-label-tertiary, #6e6e73);
          margin-top: 2px;
          font-variant-numeric: tabular-nums;
        }
      }

      .row-cost-val {
        flex-shrink: 0;
        font-size: 15px;
        font-weight: 700;
        color: var(--ios-label-primary, #1c1c1e);
        font-family: var(--ios-font-mono);
        font-variant-numeric: tabular-nums;
        text-align: right;
        padding-right: 10px;
        white-space: nowrap;
      }

      .row-arrow {
        flex-shrink: 0;
        font-size: 12px;
        color: var(--ios-label-quaternary, #8e8e93);
        transition: color 0.15s ease, transform 0.15s ease;
      }
    }

    .board-no-data {
      padding: 36px 0;
      text-align: center;
    }

    /* 底部激励 Banner */
    .cheer-banner {
      margin-top: 16px;
      background: rgba(0, 122, 255, 0.055);
      border: 0.5px solid rgba(0, 122, 255, 0.14);
      border-radius: 14px;
      padding: 14px 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 12px 16px;

      .banner-left {
        display: flex;
        align-items: center;
        gap: 12px;
        min-width: 0;

        .trophy-circle {
          width: 40px;
          height: 40px;
          border-radius: 12px;
          background: var(--ios-blue, #007aff);
          color: #ffffff;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
          box-shadow: 0 4px 12px -4px rgba(0, 122, 255, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.25);

          .trophy-svg {
            width: 20px;
            height: 20px;
          }
        }

        .banner-info {
          min-width: 0;

          .banner-title {
            font-size: 14px;
            font-weight: 600;
            color: var(--ios-label-primary, #1c1c1e);
          }

          .banner-subtitle {
            font-size: 12px;
            color: var(--ios-label-tertiary, #6e6e73);
            margin-top: 2px;
          }
        }
      }

      .banner-right {
        flex-shrink: 0;

        .cheer-action-btn {
          background: var(--ios-card-solid, #ffffff);
          color: var(--ios-blue, #007aff);
          border: 0.5px solid rgba(0, 122, 255, 0.25);
          border-radius: 999px;
          padding: 8px 16px;
          display: inline-flex;
          align-items: center;
          justify-content: center;
          gap: 6px;
          font-size: 13px;
          font-weight: 600;
          cursor: pointer;
          white-space: nowrap;
          transition: background-color 0.16s ease, border-color 0.16s ease, color 0.16s ease, transform 0.12s ease;
          box-shadow: 0 2px 6px -2px rgba(15, 23, 42, 0.08);

          &:hover {
            background: var(--ios-blue, #007aff);
            color: #ffffff;
            border-color: var(--ios-blue, #007aff);
          }

          &:active {
            transform: scale(0.98);
          }

          .btn-up-icon {
            font-size: 13px;
            font-weight: 700;
          }

          .btn-right-icon {
            font-size: 11px;
          }
        }
      }
    }
  }

  /* 平板与手机端自适应（<= 768px） */
  @media (max-width: 768px) {
    .ranking-hero-section {
      padding: 18px 14px 16px;
      border-radius: 16px;

      /* 窄屏隐藏水晶皇冠水印，彻底避免与标题及切换器重叠 */
      .hero-bg-decorations .crystal-crown-container {
        display: none;
      }

      .hero-header {
        flex-direction: column;
        align-items: stretch;
        gap: 12px;
        margin-bottom: 18px;
      }

      .header-left {
        .hero-title {
          font-size: 22px;

          .top10-highlight {
            font-size: 22px;
          }
        }

        .hero-subtitle {
          margin: 4px 0 10px;
          font-size: 12.5px;
        }
      }

      .header-right {
        width: 100%;

        .glass-pill-switcher {
          display: flex;
          width: 100%;

          .pill-switcher-item {
            flex: 1;
            min-height: 36px;
            padding: 6px 8px;
            font-size: 13px;
            text-align: center;
          }
        }
      }

      .podium-container {
        gap: 8px;
        margin-top: 4px;

        .podium-card-wrapper {
          .crown-box {
            margin-bottom: 4px;

            .crown-svg {
              width: 38px;
            }

            &.gold-crown-box {
              margin-bottom: 5px;

              .crown-svg {
                width: 46px;
              }
            }
          }

          .podium-glass-card {
            padding: 14px 6px 12px;
            border-radius: 14px;
            min-height: 148px;

            &.silver-glass,
            &.bronze-glass {
              min-height: 148px;
            }

            &.gold-glass {
              padding: 18px 8px 14px;
              min-height: 168px;
              border-radius: 16px;
            }

            .avatar-holder {
              width: 46px;
              height: 46px;
              margin-bottom: 8px;

              .inner-avatar-letter {
                font-size: 18px;
              }

              &.gold-holder {
                width: 54px;
                height: 54px;

                .inner-avatar-letter.gold-letter {
                  font-size: 22px;
                }
              }
            }

            .user-display-name {
              font-size: 12.5px;
              margin-bottom: 6px;

              &.gold-name {
                font-size: 13.5px;
              }
            }

            .cost-capsule {
              font-size: 12px;
              padding: 2px 7px;

              &.gold-cost {
                font-size: 13.5px;
                padding: 3px 9px;
              }
            }

            .cost-label {
              font-size: 10.5px;
            }
          }
        }
      }
    }

    .ranking-board-card {
      padding: 14px;
      border-radius: 16px;

      .board-table-header {
        display: flex;
        justify-content: space-between;
        padding: 0 4px 10px;

        .col-head-user {
          display: none;
        }

        .col-head-cost {
          padding-right: 0;
        }
      }

      .board-row-item {
        padding: 11px 4px;

        .row-rank-num {
          width: 26px;
          font-size: 13px;
        }

        .row-avatar {
          width: 34px;
          height: 34px;

          /deep/ .ant-avatar,
          .letter-avatar-circle {
            width: 34px !important;
            height: 34px !important;
            line-height: 34px !important;
            font-size: 13px;
          }
        }

        .row-user-details {
          padding: 0 10px;

          .user-line-top .user-name-text {
            font-size: 14px;
          }
        }

        .row-cost-val {
          font-size: 14px;
          padding-right: 6px;
        }
      }

      .cheer-banner {
        flex-direction: column;
        align-items: stretch;
        padding: 13px 14px;

        .banner-right {
          width: 100%;

          .cheer-action-btn {
            width: 100%;
            min-height: 40px;
          }
        }
      }
    }
  }

  /* 超小屏手机（<= 420px）：冠军横排独占首行，亚季军双列宽敞并排，彻底杜绝挤字截断 */
  @media (max-width: 420px) {
    .ranking-hero-section .podium-container {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
      align-items: stretch;

      .podium-card-wrapper {
        max-width: none;

        &.rank-1 {
          grid-column: 1 / -1;
          order: 1;

          .crown-box.gold-crown-box {
            margin-bottom: 4px;

            .crown-svg {
              width: 42px;
            }
          }

          .podium-glass-card.gold-glass {
            min-height: 0;
            padding: 14px;
            display: grid;
            grid-template-columns: auto minmax(0, 1fr) auto;
            grid-template-areas:
              "avatar name cost"
              "avatar label cost";
            column-gap: 12px;
            row-gap: 2px;
            text-align: left;
            align-items: center;

            .avatar-holder.gold-holder {
              grid-area: avatar;
              margin-bottom: 0;
              width: 48px;
              height: 48px;

              .inner-avatar-letter.gold-letter {
                font-size: 20px;
              }
            }

            .user-display-name.gold-name {
              grid-area: name;
              margin-bottom: 0;
              font-size: 15px;
              align-self: end;
            }

            .cost-label {
              grid-area: label;
              align-self: start;
            }

            .cost-capsule.gold-cost {
              grid-area: cost;
              margin-bottom: 0;
              font-size: 14px;
              padding: 4px 10px;
            }
          }
        }

        &.rank-2 {
          order: 2;
        }

        &.rank-3 {
          order: 3;
        }

        &.rank-2,
        &.rank-3 {
          .podium-glass-card {
            min-height: 138px;
            padding: 14px 10px 12px;
          }
        }
      }
    }
  }
}
</style>

<style lang="less">
/* 用户排行详情弹窗（对齐全局 iOS 轻量毛玻璃弹窗体系） */
.ranking-detail-modal {
  .ant-modal-close {
    top: 12px;
    right: 12px;
    color: var(--ios-label-tertiary, #6e6e73);
  }

  .detail-modal-body {
    padding: 4px 0 0;

    .detail-top-card {
      text-align: center;
      padding-bottom: 18px;
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      position: relative;

      .detail-rank-badge {
        display: inline-block;
        padding: 3px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        margin-bottom: 12px;

        &.rank-badge-1 {
          background: rgba(255, 193, 7, 0.16);
          color: #9a5b00;
        }
        &.rank-badge-2 {
          background: rgba(100, 116, 139, 0.12);
          color: #3b4b61;
        }
        &.rank-badge-3 {
          background: rgba(205, 110, 45, 0.12);
          color: #9a4514;
        }
        &:not(.rank-badge-1):not(.rank-badge-2):not(.rank-badge-3) {
          background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
          color: var(--ios-label-secondary, #48484a);
        }
      }

      .detail-avatar-box {
        display: flex;
        justify-content: center;
        margin-bottom: 10px;

        .detail-letter-avatar {
          width: 64px;
          height: 64px;
          border-radius: 50%;
          background: linear-gradient(180deg, #1b88ff 0%, #007aff 100%);
          color: #fff;
          font-size: 26px;
          font-weight: 700;
          display: flex;
          align-items: center;
          justify-content: center;
          box-shadow: 0 8px 20px -8px rgba(0, 122, 255, 0.45);
        }
      }

      .detail-username {
        font-size: 18px;
        font-weight: 700;
        color: var(--ios-label-primary, #1c1c1e);
        margin-bottom: 6px;
        word-break: break-word;
      }

      .detail-role-tag {
        span {
          display: inline-block;
          font-size: 11.5px;
          font-weight: 500;
          padding: 2px 10px;
          border-radius: 999px;

          &.tag-user {
            background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
            color: var(--ios-blue, #007aff);
          }
          &.tag-admin {
            background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
            color: var(--ios-indigo, #5856d6);
          }
        }
      }
    }

    .detail-metrics-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
      padding: 16px 0;

      .metric-card {
        background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
        border-radius: 12px;
        padding: 12px 10px;
        text-align: center;
        min-width: 0;

        .metric-label {
          font-size: 11.5px;
          color: var(--ios-label-tertiary, #6e6e73);
          margin-bottom: 4px;
        }

        .metric-value {
          font-size: 15.5px;
          font-weight: 700;
          color: var(--ios-label-primary, #1c1c1e);
          font-family: var(--ios-font-mono);
          font-variant-numeric: tabular-nums;
          word-break: break-word;

          &.highlight {
            color: var(--ios-blue, #007aff);
            font-size: 17px;
          }

          &.small {
            font-size: 13px;
            font-weight: 600;
            color: var(--ios-label-secondary, #48484a);
          }
        }
      }
    }

    .detail-admin-actions {
      margin-top: 4px;
    }
  }

  @media (max-width: 420px) {
    .detail-modal-body {
      .detail-metrics-grid {
        gap: 8px;

        .metric-card {
          padding: 10px 8px;

          .metric-value {
            font-size: 14px;

            &.highlight {
              font-size: 15.5px;
            }
          }
        }
      }
    }
  }
}
</style>

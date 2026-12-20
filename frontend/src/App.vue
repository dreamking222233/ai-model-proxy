<template>
  <div id="app">
    <!-- 静态柔光环境底色（零动画、零滤镜，提供纯净瓷白/暗色层次） -->
    <div class="global-aurora-bg"></div>
    <router-view />
  </div>
</template>

<script>
export default {
  name: 'App',
  created() {
    try {
      const saved = localStorage.getItem('xiaole_theme')
      if (saved === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark')
      } else {
        document.documentElement.removeAttribute('data-theme')
      }
    } catch (e) {
      // ignore storage errors
    }
  }
}
</script>

<style>
#app {
  min-height: 100%;
  height: 100%;
  position: relative;
}

/* 静态冷瓷白 / 曜石暗色画布背景 */
.global-aurora-bg {
  position: fixed;
  inset: 0;
  z-index: -1;
  background: var(--ios-ambient-bg, linear-gradient(180deg, #F4F7FB 0%, #EDF1F7 100%));
  pointer-events: none;
  transition: background 0.2s ease;
}

.gradient-text {
  color: var(--ios-blue, #0071E3);
}

/* Override Ant Design default layout backgrounds */
.ant-layout,
.ant-layout-header,
.ant-layout-content,
.ant-layout-sider {
  background: transparent !important;
}

body {
  margin: 0;
  background-color: var(--ios-canvas-solid, #EEF2F7);
  color: var(--ios-label-primary, #0F172A);
}

/* Lightweight local replacement for Animate.css classes used by existing pages */
.animate__animated {
  animation-duration: 0.2s;
  animation-fill-mode: both;
}

.animate__fadeIn,
.animate__fadeInUp,
.animate__fadeInDown,
.animate__fadeInLeft,
.animate__fadeInRight {
  animation-name: ios-fade-in;
}

@keyframes ios-fade-in {
  from {
    opacity: 0;
    transform: translate3d(0, 4px, 0);
  }
  to {
    opacity: 1;
    transform: translate3d(0, 0, 0);
  }
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation: none !important;
    animation-delay: 0ms !important;
    scroll-behavior: auto !important;
    transition-duration: 0.001ms !important;
  }
}
</style>

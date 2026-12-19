const { defineConfig } = require('@vue/cli-service')
module.exports = defineConfig({
  transpileDependencies: true,
  productionSourceMap: false,
  chainWebpack: config => {
    config.module.rule('markdown').test(/\.md$/).type('asset/source')
  },
  devServer: {
    host: '0.0.0.0',
    port: 8081,
    allowedHosts: 'all',
    historyApiFallback: {
      disableDotRule: true,
      htmlAcceptHeaders: ['text/html', 'application/xhtml+xml'],
      rewrites: [
        { from: /^\/api\/.*$/, to: context => context.parsedUrl.pathname },
        { from: /^\/v1\/.*$/, to: context => context.parsedUrl.pathname },
        { from: /./, to: '/index.html' },
      ],
    },
    proxy: {
      '^/api': {
        target: 'http://127.0.0.1:8085',
        changeOrigin: false,
      },
      '^/v1': {
        target: 'http://127.0.0.1:8085',
        changeOrigin: false,
      },
    },
  },
  css: {
    loaderOptions: {
      less: {
        lessOptions: {
          modifyVars: {
            'primary-color': '#007aff',
            'border-radius-base': '10px',
            'link-color': '#007aff',
            'success-color': '#34c759',
            'warning-color': '#ff9500',
            'error-color': '#ff3b30',
          },
          javascriptEnabled: true,
        },
      },
    },
  },
})

const path = require('path');
const HtmlWebpackPlugin = require('html-webpack-plugin');
const webpack = require('webpack');

module.exports = {
    entry: './src/index.js',
    output: {
        path: path.resolve(__dirname, 'dist'),
        filename: 'bundle.js',
    },
    module: {
        rules: [
            {
                test: /\.js$/,
                exclude: /node_modules/,
                use: 'babel-loader',
            },
            {
                test: /\.css$/,
                use: ['style-loader', 'css-loader'],
            },
            {
                test: /\.(png|jpg|gif|svg)$/i, // PNG, JPG, GIF ve SVG dosyaları için loader
                type: 'asset/resource', // Webpack 5 için önerilen yöntem
            }
        ],
    },
    resolve: {
        fallback: {
            "util": require.resolve("util/"), // Eksik "util" modülü için polyfill
            "process": require.resolve("process/browser"), // Webpack için "process" değişkenini sağlar
            "buffer": require.resolve("buffer/"), // Eksik "Buffer" nesnesi için polyfill
        },
    },
    plugins: [
        new HtmlWebpackPlugin({
            template: './public/index.html',
        }),
        new webpack.ProvidePlugin({
            process: 'process/browser', // Tarayıcıda "process" kullanılmasını sağlar
            Buffer: ['buffer', 'Buffer'], // Eksik Buffer nesnesini tarayıcıya ekler
        }),
    ],
    devServer: {
        static: './dist',
        port: 8080, // Match the internal port in the container
        hot: true,
        liveReload: true,
        client: {
          webSocketURL: {
            hostname: 'localhost',
            port: 3000, // Host port for WebSocket connections
            pathname: '/ws',
          },
        },
      },     
};

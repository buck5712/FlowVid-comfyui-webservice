/**
 * ComfyUI 下載按鈕修復腳本
 * 
 * 這個腳本可以讓 ComfyUI 的下載按鈕使用和右鍵下載一樣的方式
 * （使用相對路徑，自動使用當前協議和域名）
 * 
 * 使用方法：
 * 1. 將此腳本注入到 ComfyUI 頁面（透過瀏覽器擴展或 nginx 注入）
 * 2. 或修改 ComfyUI 的源碼，將下載按鈕的 URL 構建邏輯改為使用相對路徑
 */

(function() {
    'use strict';
    
    console.log('[ComfyUI Download Fix] 初始化...');
    
    /**
     * 修復下載 URL，將絕對 HTTP URL 轉換為相對路徑
     */
    function fixDownloadUrl(url) {
        // 如果 URL 已經是相對路徑或 HTTPS，直接返回
        if (url.startsWith('/') || url.startsWith('./') || url.startsWith('https://')) {
            return url;
        }
        
        // 如果是 HTTP 的絕對 URL，提取路徑部分
        if (url.startsWith('http://')) {
            try {
                const urlObj = new URL(url);
                // 返回相對路徑
                return urlObj.pathname + urlObj.search;
            } catch (e) {
                console.error('[ComfyUI Download Fix] URL 解析失敗:', e);
                return url;
            }
        }
        
        return url;
    }
    
    /**
     * 使用當前協議和域名構建下載 URL
     */
    function buildDownloadUrl(filename, subfolder = '', type = 'output') {
        const protocol = window.location.protocol;  // 'https:'
        const hostname = window.location.hostname;   // 'aiad.owgps.net'
        const pathname = window.location.pathname;   // '/comfyui/' 或 '/'
        
        // 構建相對路徑（推薦）
        let downloadPath = '/comfyui/view';
        if (pathname.includes('/comfyui')) {
            downloadPath = './view';  // 如果在 /comfyui 目錄下，使用相對路徑
        }
        
        const params = new URLSearchParams({
            filename: filename,
            type: type
        });
        if (subfolder) {
            params.append('subfolder', subfolder);
        }
        
        return `${downloadPath}?${params.toString()}`;
    }
    
    /**
     * 監聽並修復下載按鈕的點擊事件
     */
    function interceptDownloadButtons() {
        // 方法 1: 監聽所有 <a> 標籤的下載
        document.addEventListener('click', function(e) {
            const target = e.target.closest('a[href*="/view?"]');
            if (target && target.href.includes('/view?')) {
                const originalUrl = target.href;
                const fixedUrl = fixDownloadUrl(originalUrl);
                
                if (originalUrl !== fixedUrl) {
                    console.log('[ComfyUI Download Fix] 修復下載 URL:', {
                        原始: originalUrl,
                        修復後: fixedUrl
                    });
                    
                    // 阻止默認行為
                    e.preventDefault();
                    
                    // 使用修復後的 URL
                    const link = document.createElement('a');
                    link.href = fixedUrl;
                    link.download = target.download || '';
                    link.target = '_blank';
                    document.body.appendChild(link);
                    link.click();
                    document.body.removeChild(link);
                    
                    return false;
                }
            }
        }, true);  // 使用捕獲階段
        
        // 方法 2: 修復所有包含 /view 的連結
        function fixAllDownloadLinks() {
            const links = document.querySelectorAll('a[href*="/view?"]');
            links.forEach(link => {
                const originalUrl = link.href;
                const fixedUrl = fixDownloadUrl(originalUrl);
                
                if (originalUrl !== fixedUrl) {
                    console.log('[ComfyUI Download Fix] 修復連結:', {
                        原始: originalUrl,
                        修復後: fixedUrl
                    });
                    link.href = fixedUrl;
                }
            });
        }
        
        // 初始修復
        fixAllDownloadLinks();
        
        // 監聽 DOM 變化（ComfyUI 可能動態添加元素）
        const observer = new MutationObserver(function(mutations) {
            fixAllDownloadLinks();
        });
        
        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }
    
    /**
     * 修復 window.open 調用
     */
    function interceptWindowOpen() {
        const originalOpen = window.open;
        window.open = function(url, target, features) {
            if (url && url.includes('/view?')) {
                const fixedUrl = fixDownloadUrl(url);
                console.log('[ComfyUI Download Fix] 修復 window.open:', {
                    原始: url,
                    修復後: fixedUrl
                });
                return originalOpen.call(this, fixedUrl, target, features);
            }
            return originalOpen.call(this, url, target, features);
        };
    }
    
    /**
     * 修復 fetch API 調用（如果下載按鈕使用 fetch）
     */
    function interceptFetch() {
        const originalFetch = window.fetch;
        window.fetch = function(url, options) {
            if (typeof url === 'string' && url.includes('/view?')) {
                const fixedUrl = fixDownloadUrl(url);
                if (url !== fixedUrl) {
                    console.log('[ComfyUI Download Fix] 修復 fetch:', {
                        原始: url,
                        修復後: fixedUrl
                    });
                }
                return originalFetch.call(this, fixedUrl, options);
            }
            return originalFetch.call(this, url, options);
        };
    }
    
    // 等待 DOM 加載完成
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', function() {
            interceptDownloadButtons();
            interceptWindowOpen();
            interceptFetch();
        });
    } else {
        interceptDownloadButtons();
        interceptWindowOpen();
        interceptFetch();
    }
    
    console.log('[ComfyUI Download Fix] 已啟用');
})();




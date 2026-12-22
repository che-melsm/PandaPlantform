/**
 * 网络请求调试工具
 * 在浏览器控制台中使用
 */

// 监听 XMLHttpRequest
function monitorXHR() {
  const originalOpen = XMLHttpRequest.prototype.open;
  const originalSend = XMLHttpRequest.prototype.send;
  
  XMLHttpRequest.prototype.open = function(method, url) {
    this._method = method;
    this._url = url;
    this._requestHeaders = {};
    
    // 监听状态变化
    this.addEventListener('readystatechange', function() {
      if (this.readyState === 4) {
        const now = new Date().toISOString();
        console.group(`XHR ${this._method} ${this._url} (${now})`);
        console.log('状态:', this.status);
        console.log('请求头:', this._requestHeaders);
        console.log('响应头:', this.getAllResponseHeaders());
        
        try {
          // 尝试解析JSON响应
          const responseObj = JSON.parse(this.responseText);
          console.log('响应数据:', responseObj);
        } catch (e) {
          // 不是JSON格式
          console.log('响应内容:', this.responseText);
        }
        
        console.groupEnd();
      }
    });
    
    originalOpen.apply(this, arguments);
  };
  
  XMLHttpRequest.prototype.send = function(data) {
    if (data) {
      if (typeof data === 'string') {
        try {
          const requestData = JSON.parse(data);
          console.group(`发送请求 ${this._method} ${this._url}`);
          console.log('请求数据:', requestData);
          console.groupEnd();
        } catch (e) {
          console.group(`发送请求 ${this._method} ${this._url}`);
          console.log('原始请求数据:', data);
          console.groupEnd();
        }
      } else {
        console.group(`发送请求 ${this._method} ${this._url}`);
        console.log('原始请求数据:', data);
        console.groupEnd();
      }
    }
    
    originalSend.apply(this, arguments);
  };
  
  XMLHttpRequest.prototype.setRequestHeader = function(header, value) {
    this._requestHeaders[header] = value;
    XMLHttpRequest.prototype.setRequestHeader.apply(this, arguments);
  };
  
  console.log('XHR 监听已开启');
}

// 监听 Fetch 请求
function monitorFetch() {
  const originalFetch = window.fetch;
  
  window.fetch = function(resource, init) {
    const url = typeof resource === 'string' ? resource : resource.url;
    const method = init?.method || 'GET';
    
    console.group(`Fetch ${method} ${url}`);
    
    if (init && init.body) {
      try {
        const requestData = JSON.parse(init.body);
        console.log('请求数据:', requestData);
      } catch (e) {
        console.log('原始请求数据:', init.body);
      }
    }
    
    if (init && init.headers) {
      console.log('请求头:', init.headers);
    }
    
    console.groupEnd();
    
    return originalFetch.apply(this, arguments).then(response => {
      const clonedResponse = response.clone();
      
      clonedResponse.text().then(data => {
        const now = new Date().toISOString();
        console.group(`Fetch 响应 ${method} ${url} (${now})`);
        console.log('状态:', clonedResponse.status);
        
        try {
          // 尝试解析JSON响应
          const responseObj = JSON.parse(data);
          console.log('响应数据:', responseObj);
        } catch (e) {
          // 不是JSON格式
          console.log('响应内容:', data);
        }
        
        console.groupEnd();
      });
      
      return response;
    });
  };
  
  console.log('Fetch 监听已开启');
}

// 导出功能
window.monitorNetworkRequests = function() {
  monitorXHR();
  monitorFetch();
  console.log('网络监控已启动，所有API请求将被记录');
};

window.debugLoginFlow = async function(username, password) {
  console.group('===== 登录流程调试 =====');
  
  try {
    const userStore = window._vueApp?.$pinia?.state?.value?.user;
    
    if (!userStore) {
      console.error('无法访问用户存储，请确保已加载Pinia');
      return;
    }
    
    console.log('1. 当前用户状态:', {
      isLoggedIn: !!userStore.token,
      token: userStore.token,
      userInfo: userStore.userInfo
    });
    
    if (username && password) {
      console.log('2. 尝试执行登录');
      
      // 假设有一个全局的API对象
      try {
        const response = await fetch('/api/users/login/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            username,
            password
          })
        });
        
        const data = await response.json();
        
        console.log('3. 登录响应:', {
          status: response.status,
          data
        });
        
        return { success: true, data };
      } catch (error) {
        console.error('3. 登录请求失败:', error);
        return { success: false, error };
      }
    } else {
      console.log('2. 未提供用户名或密码，跳过登录尝试');
    }
  } catch (error) {
    console.error('调试过程发生错误:', error);
  } finally {
    console.groupEnd();
  }
};

// 自动加载
console.log('网络调试工具已加载，执行 monitorNetworkRequests() 开始监控网络请求'); 
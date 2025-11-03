// 性能监控服务
class PerformanceService {
  private metrics: Map<string, number[]> = new Map();
  private observers: PerformanceObserver[] = [];
  
  // 初始化性能监控
  init() {
    // 监控页面加载性能
    this.observePageLoad();
    
    // 监控长任务
    this.observeLongTasks();
    
    // 监控资源加载
    this.observeResourceLoad();
  }
  
  // 观察页面加载性能
  private observePageLoad() {
    const observer = new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.entryType === 'navigation') {
          this.recordMetric('page_load_time', entry.loadEventEnd - entry.loadEventStart);
          this.recordMetric('dom_content_loaded', entry.domContentLoadedEventEnd - entry.domContentLoadedEventStart);
          this.recordMetric('first_paint', entry.loadEventEnd - entry.fetchStart);
        }
      }
    });
    
    observer.observe({ entryTypes: ['navigation'] });
    this.observers.push(observer);
  }
  
  // 观察长任务
  private observeLongTasks() {
    const observer = new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.entryType === 'longtask') {
          this.recordMetric('long_task_duration', entry.duration);
          
          // 如果长任务超过50ms，记录警告
          if (entry.duration > 50) {
            console.warn('检测到长任务:', entry);
          }
        }
      }
    });
    
    observer.observe({ entryTypes: ['longtask'] });
    this.observers.push(observer);
  }
  
  // 观察资源加载
  private observeResourceLoad() {
    const observer = new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.entryType === 'resource') {
          // 记录不同类型的资源加载时间
          const resourceType = this.getResourceType(entry.name);
          this.recordMetric(`${resourceType}_load_time`, entry.responseEnd - entry.fetchStart);
        }
      }
    });
    
    observer.observe({ entryTypes: ['resource'] });
    this.observers.push(observer);
  }
  
  // 获取资源类型
  private getResourceType(url: string): string {
    if (url.includes('.js')) return 'javascript';
    if (url.includes('.css')) return 'css';
    if (url.includes('.png') || url.includes('.jpg') || url.includes('.jpeg') || url.includes('.gif') || url.includes('.webp')) return 'image';
    if (url.includes('.woff') || url.includes('.woff2') || url.includes('.ttf')) return 'font';
    return 'other';
  }
  
  // 记录性能指标
  recordMetric(name: string, value: number) {
    if (!this.metrics.has(name)) {
      this.metrics.set(name, []);
    }
    
    const metrics = this.metrics.get(name)!;
    metrics.push(value);
    
    // 限制存储的指标数量，避免内存泄漏
    if (metrics.length > 100) {
      metrics.shift();
    }
    
    // 实时监控关键指标
    this.monitorCriticalMetrics(name, value);
  }
  
  // 监控关键指标
  private monitorCriticalMetrics(name: string, value: number) {
    switch (name) {
      case 'page_load_time':
        if (value > 3000) {
          console.warn(`页面加载时间过长: ${value}ms`);
        }
        break;
      case 'long_task_duration':
        if (value > 100) {
          console.warn(`检测到超长任务: ${value}ms`);
        }
        break;
    }
  }
  
  // 获取平均指标值
  getAverageMetric(name: string): number | null {
    const metrics = this.metrics.get(name);
    if (!metrics || metrics.length === 0) return null;
    
    const sum = metrics.reduce((acc, val) => acc + val, 0);
    return sum / metrics.length;
  }
  
  // 获取指标统计信息
  getMetricStats(name: string): { min: number; max: number; avg: number; count: number } | null {
    const metrics = this.metrics.get(name);
    if (!metrics || metrics.length === 0) return null;
    
    const min = Math.min(...metrics);
    const max = Math.max(...metrics);
    const sum = metrics.reduce((acc, val) => acc + val, 0);
    const avg = sum / metrics.length;
    
    return { min, max, avg, count: metrics.length };
  }
  
  // 获取所有指标
  getAllMetrics(): Record<string, number[]> {
    const result: Record<string, number[]> = {};
    for (const [key, value] of this.metrics.entries()) {
      result[key] = [...value];
    }
    return result;
  }
  
  // 清理资源
  destroy() {
    this.observers.forEach(observer => observer.disconnect());
    this.observers = [];
    this.metrics.clear();
  }
  
  // 内存使用监控
  monitorMemoryUsage() {
    if ('memory' in performance) {
      const memory = (performance as any).memory;
      return {
        used: Math.round(memory.usedJSHeapSize / 1048576 * 100) / 100, // MB
        total: Math.round(memory.totalJSHeapSize / 1048576 * 100) / 100, // MB
        limit: Math.round(memory.jsHeapSizeLimit / 1048576 * 100) / 100 // MB
      };
    }
    return null;
  }
  
  // 检查内存使用情况
  checkMemoryUsage() {
    const memory = this.monitorMemoryUsage();
    if (memory && memory.used > memory.limit * 0.8) {
      console.warn('内存使用率过高:', memory);
      return true;
    }
    return false;
  }
}

// 创建并导出性能服务实例
export const performanceService = new PerformanceService();

// 初始化性能监控
performanceService.init();
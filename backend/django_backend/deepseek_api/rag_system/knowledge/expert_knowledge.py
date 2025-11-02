"""
运维专家知识库
"""
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class ExpertKnowledgeBase:
    """运维专家知识库"""
    
    def __init__(self, config):
        self.config = config
        self.knowledge = self._load_comprehensive_knowledge()
        logger.info(f"✅ 知识库加载完成: {len(self.knowledge)} 条专业知识")
    
    def _load_comprehensive_knowledge(self) -> List[Dict[str, Any]]:
        """加载全面的专业知识"""
        knowledge = []
        
        # ==================== Java 异常知识 ====================
        java_knowledge = [
            {
                "content": "OutOfMemoryError: Java heap space处理流程: 1.立即使用jmap -heap PID查看堆内存使用情况 2.生成堆转储jmap -dump:format=b,file=heap.hprof PID 3.使用MAT工具分析heap.hprof找出内存占用大户 4.临时解决增加-Xmx参数(建议物理内存的70%) 5.长期方案检查代码中的集合、缓存是否存在泄漏",
                "metadata": {
                    "category": "java",
                    "severity": "critical",
                    "topic": "oom_heap",
                    "keywords": ["outofmemory", "heap space", "oom"]
                }
            },
            {
                "content": "OutOfMemoryError: Metaspace处理: 1.方法区(元空间)溢出通常由类加载过多引起 2.增加-XX:MaxMetaspaceSize=512m 3.检查是否存在类加载器泄漏 4.排查动态代理、反射、CGLib等使用 5.使用-XX:+TraceClassLoading追踪类加载",
                "metadata": {
                    "category": "java",
                    "severity": "high",
                    "topic": "oom_metaspace",
                    "keywords": ["metaspace", "permgen"]
                }
            },
            {
                "content": "NullPointerException快速定位: 1.查看堆栈跟踪找到具体行号 2.检查该行的对象调用链是否有null 3.使用IDE的空指针警告功能 4.添加Objects.requireNonNull或Optional包装 5.在关键位置添加断言assert obj != null",
                "metadata": {
                    "category": "java",
                    "severity": "medium",
                    "topic": "npe",
                    "keywords": ["nullpointer", "npe"]
                }
            },
            {
                "content": "StackOverflowError解决: 1.通常由无限递归引起,检查递归终止条件 2.临时方案增加栈大小-Xss2m(默认1m) 3.将递归改为循环实现 4.检查是否存在循环依赖注入 5.分析堆栈深度,找出递归调用点",
                "metadata": {
                    "category": "java",
                    "severity": "high",
                    "topic": "stackoverflow",
                    "keywords": ["stackoverflow", "recursion"]
                }
            },
            {
                "content": "ClassNotFoundException/NoClassDefFoundError: 1.检查类路径和依赖配置 2.验证jar包是否正确打包 3.排查版本冲突使用mvn dependency:tree 4.检查类加载器层级 5.确认运行时classpath是否包含该类",
                "metadata": {
                    "category": "java",
                    "severity": "high",
                    "topic": "classnotfound",
                    "keywords": ["classnotfound", "noclassdef"]
                }
            },
            {
                "content": "线程池配置最佳实践: 1.CPU密集型任务: corePoolSize=CPU核数+1 2.IO密集型: corePoolSize=CPU核数*2 3.最大线程数maxPoolSize建议不超过CPU核数*4 4.队列选择LinkedBlockingQueue(有界,防止OOM) 5.拒绝策略优先使用CallerRunsPolicy避免任务丢失",
                "metadata": {
                    "category": "java",
                    "severity": "medium",
                    "topic": "threadpool",
                    "keywords": ["threadpool", "executor"]
                }
            },
            {
                "content": "线程死锁排查: 1.使用jstack PID生成线程转储 2.搜索'Found one Java-level deadlock'关键字 3.分析死锁线程持有和等待的锁 4.确保多个线程以相同顺序获取锁 5.使用ReentrantLock的tryLock()设置超时",
                "metadata": {
                    "category": "java",
                    "severity": "high",
                    "topic": "deadlock",
                    "keywords": ["deadlock", "thread"]
                }
            },
            {
                "content": "GC停顿时间过长优化: 1.使用-XX:+PrintGCDetails查看GC日志 2.分析Full GC频率和耗时 3.调整新生代和老年代比例-XX:NewRatio=2 4.使用G1收集器替代CMS: -XX:+UseG1GC 5.设置GC停顿目标-XX:MaxGCPauseMillis=200",
                "metadata": {
                    "category": "java",
                    "severity": "high",
                    "topic": "gc_tuning",
                    "keywords": ["gc", "garbage collection", "full gc"]
                }
            }
        ]
        knowledge.extend(java_knowledge)
        
        # ==================== 数据库知识 ====================
        database_knowledge = [
            {
                "content": "MySQL慢查询优化五步法: 1.开启慢查询日志SET GLOBAL slow_query_log=ON 2.设置阈值SET GLOBAL long_query_time=2 3.使用EXPLAIN分析执行计划 4.重点关注type列(ALL全表扫描最差,const/eq_ref最优) 5.检查rows扫描行数,超过10000需优化",
                "metadata": {
                    "category": "database",
                    "severity": "high",
                    "topic": "slow_query",
                    "keywords": ["slow query", "慢查询", "mysql"]
                }
            },
            {
                "content": "索引设计黄金法则: 1.为WHERE/JOIN/ORDER BY列建索引 2.选择区分度高的列(distinct值多) 3.复合索引遵循最左前缀原则 4.避免对低基数列(性别、状态)单独建索引 5.控制单表索引数量5个以内,避免更新性能下降",
                "metadata": {
                    "category": "database",
                    "severity": "medium",
                    "topic": "index_design",
                    "keywords": ["index", "索引", "explain"]
                }
            },
            {
                "content": "数据库死锁分析: 1.执行SHOW ENGINE INNODB STATUS查看最近死锁 2.找到LATEST DETECTED DEADLOCK部分 3.分析两个事务持有和等待的锁 4.解决方案:保证多事务以相同顺序访问表 5.缩短事务持有锁时间,拆分大事务",
                "metadata": {
                    "category": "database",
                    "severity": "high",
                    "topic": "deadlock",
                    "keywords": ["deadlock", "死锁"]
                }
            },
            {
                "content": "连接池泄漏排查: 1.监控活跃连接数show processlist 2.检查代码是否使用try-with-resources自动关闭 3.配置removeAbandonedTimeout=60检测泄漏连接 4.设置maxWait=10000避免无限等待 5.调整maxActive连接数(建议CPU核数*2)",
                "metadata": {
                    "category": "database",
                    "severity": "critical",
                    "topic": "connection_leak",
                    "keywords": ["connection", "连接池", "pool"]
                }
            },
            {
                "content": "数据库锁等待超时: 1.报错Lock wait timeout exceeded 2.执行SELECT * FROM information_schema.innodb_trx查看事务 3.找到长时间运行的事务trx_started 4.使用KILL QUERY thread_id终止阻塞事务 5.优化事务逻辑,减少持锁时间",
                "metadata": {
                    "category": "database",
                    "severity": "high",
                    "topic": "lock_timeout",
                    "keywords": ["lock wait timeout", "锁等待"]
                }
            },
            {
                "content": "MySQL主从延迟解决: 1.在从库执行SHOW SLAVE STATUS检查Seconds_Behind_Master 2.检查主库binlog写入压力 3.从库开启并行复制slave_parallel_workers=4 4.优化从库硬件(SSD、增加内存) 5.考虑读写分离,减轻主库压力",
                "metadata": {
                    "category": "database",
                    "severity": "medium",
                    "topic": "replication_lag",
                    "keywords": ["replication", "主从延迟", "slave"]
                }
            }
        ]
        knowledge.extend(database_knowledge)
        
        # ==================== 网络故障知识 ====================
        network_knowledge = [
            {
                "content": "Connection timeout排查流程: 1.使用telnet IP PORT测试端口连通性 2.检查防火墙规则iptables -L -n 3.验证目标服务是否运行netstat -tlnp|grep PORT 4.使用traceroute检查网络路由 5.检查DNS解析nslookup domain",
                "metadata": {
                    "category": "network",
                    "severity": "critical",
                    "topic": "connection_timeout",
                    "keywords": ["timeout", "connection refused"]
                }
            },
            {
                "content": "TCP连接数过多处理: 1.查看TIME_WAIT状态连接netstat -an|grep TIME_WAIT|wc -l 2.调整内核参数net.ipv4.tcp_tw_reuse=1 3.减小net.ipv4.tcp_fin_timeout=30(默认60) 4.增加端口范围net.ipv4.ip_local_port_range=10000 65000 5.应用层使用连接池复用连接",
                "metadata": {
                    "category": "network",
                    "severity": "high",
                    "topic": "too_many_connections",
                    "keywords": ["too many", "connection", "time_wait"]
                }
            },
            {
                "content": "DNS解析故障: 1.使用nslookup或dig测试域名解析 2.检查/etc/resolv.conf中DNS服务器配置 3.测试DNS服务器连通性ping 8.8.8.8 4.检查是否配置hosts文件 5.清除DNS缓存systemctl restart systemd-resolved",
                "metadata": {
                    "category": "network",
                    "severity": "high",
                    "topic": "dns_failure",
                    "keywords": ["dns", "resolution", "nslookup"]
                }
            },
            {
                "content": "网络丢包排查: 1.使用ping测试丢包率 2.使用mtr命令追踪路由和丢包点 3.检查网卡统计信息ifconfig查看errors和dropped 4.查看网络设备状态ethtool eth0 5.检查系统资源是否耗尽(内存、CPU)",
                "metadata": {
                    "category": "network",
                    "severity": "high",
                    "topic": "packet_loss",
                    "keywords": ["packet loss", "丢包", "ping"]
                }
            }
        ]
        knowledge.extend(network_knowledge)
        
        # ==================== 系统性能知识 ====================
        system_knowledge = [
            {
                "content": "CPU使用率100%排查: 1.使用top查看占用CPU的进程 2.top -Hp PID查看该进程的线程 3.将线程ID转为16进制printf '%x' TID 4.在jstack输出中搜索该线程 5.分析线程堆栈,定位热点代码",
                "metadata": {
                    "category": "system",
                    "severity": "critical",
                    "topic": "cpu_high",
                    "keywords": ["cpu", "100%", "high"]
                }
            },
            {
                "content": "内存使用率高排查: 1.使用free -m查看内存使用 2.ps aux --sort=-%mem|head查看内存占用进程 3.使用pmap -x PID分析进程内存分布 4.检查/proc/meminfo的Cached和Buffers 5.必要时清理缓存echo 3 > /proc/sys/vm/drop_caches",
                "metadata": {
                    "category": "system",
                    "severity": "high",
                    "topic": "memory_high",
                    "keywords": ["memory", "内存", "oom"]
                }
            },
            {
                "content": "磁盘IO高排查: 1.使用iostat -x 1查看磁盘IO统计 2.关注%util接近100%的磁盘 3.使用iotop找出IO占用高的进程 4.检查是否存在大量小文件读写 5.优化方案:使用SSD、增加内存缓存、异步IO",
                "metadata": {
                    "category": "system",
                    "severity": "high",
                    "topic": "disk_io_high",
                    "keywords": ["disk", "io", "iostat"]
                }
            },
            {
                "content": "系统负载高(Load Average)分析: 1.查看uptime获取1/5/15分钟负载 2.负载超过CPU核数表示有任务等待 3.使用vmstat 1查看r列(运行队列)和b列(阻塞队列) 4.r列高说明CPU不足,b列高说明IO瓶颈 5.结合top、iostat综合分析",
                "metadata": {
                    "category": "system",
                    "severity": "high",
                    "topic": "load_high",
                    "keywords": ["load", "average", "vmstat"]
                }
            },
            {
                "content": "磁盘空间不足: 1.使用df -h查看磁盘使用率 2.使用du -sh /*查找占用空间大的目录 3.清理日志文件find /var/log -name '*.log' -mtime +30 -delete 4.清理Docker镜像docker system prune -a 5.扩容磁盘或挂载新磁盘",
                "metadata": {
                    "category": "system",
                    "severity": "critical",
                    "topic": "disk_full",
                    "keywords": ["disk full", "no space", "磁盘满"]
                }
            }
        ]
        knowledge.extend(system_knowledge)
        
        # ==================== Kubernetes知识 ====================
        k8s_knowledge = [
            {
                "content": "Pod CrashLoopBackOff排查: 1.查看Pod日志kubectl logs POD_NAME --previous 2.查看Pod事件kubectl describe pod POD_NAME 3.检查容器启动命令是否正确 4.验证健康检查配置livenessProbe/readinessProbe 5.检查资源限制是否过小resources.limits",
                "metadata": {
                    "category": "kubernetes",
                    "severity": "critical",
                    "topic": "crashloop",
                    "keywords": ["crashloop", "crash", "pod"]
                }
            },
            {
                "content": "ImagePullBackOff解决: 1.验证镜像名称和标签kubectl describe pod查看Image字段 2.检查镜像仓库认证kubectl get secret 3.手动拉取镜像测试docker pull IMAGE 4.检查imagePullPolicy策略 5.确认网络能访问镜像仓库",
                "metadata": {
                    "category": "kubernetes",
                    "severity": "high",
                    "topic": "imagepull",
                    "keywords": ["imagepull", "image", "pull"]
                }
            },
            {
                "content": "Pod Pending状态排查: 1.kubectl describe pod查看Events 2.常见原因:资源不足(CPU/内存) 3.检查节点状态kubectl get nodes 4.查看节点资源kubectl top nodes 5.检查Pod亲和性配置nodeSelector/affinity",
                "metadata": {
                    "category": "kubernetes",
                    "severity": "high",
                    "topic": "pod_pending",
                    "keywords": ["pending", "scheduling"]
                }
            },
            {
                "content": "Service无法访问: 1.检查Service配置kubectl get svc 2.验证endpoints是否正常kubectl get endpoints 3.测试Pod间网络kubectl exec POD -- curl SERVICE_IP 4.检查NetworkPolicy是否阻止流量 5.验证Service端口和targetPort配置",
                "metadata": {
                    "category": "kubernetes",
                    "severity": "high",
                    "topic": "service_unavailable",
                    "keywords": ["service", "endpoint", "网络不通"]
                }
            },
            {
                "content": "Node NotReady排查: 1.查看节点状态kubectl describe node NODE_NAME 2.检查kubelet服务systemctl status kubelet 3.查看kubelet日志journalctl -u kubelet 4.检查磁盘空间和inode 5.验证网络插件(Calico/Flannel)是否正常",
                "metadata": {
                    "category": "kubernetes",
                    "severity": "critical",
                    "topic": "node_notready",
                    "keywords": ["notready", "node", "kubelet"]
                }
            }
        ]
        knowledge.extend(k8s_knowledge)
        
        logger.info(f"📚 知识库详情: Java({len(java_knowledge)}) 数据库({len(database_knowledge)}) 网络({len(network_knowledge)}) 系统({len(system_knowledge)}) K8s({len(k8s_knowledge)})")
        
        return knowledge
    
    def get_all_knowledge(self) -> List[Dict[str, Any]]:
        """获取所有知识"""
        return self.knowledge
    
    def get_by_category(self, category: str) -> List[Dict[str, Any]]:
        """按类别获取知识"""
        return [k for k in self.knowledge if k['metadata'].get('category') == category]
    
    def get_by_severity(self, severity: str) -> List[Dict[str, Any]]:
        """按严重程度获取知识"""
        return [k for k in self.knowledge if k['metadata'].get('severity') == severity]
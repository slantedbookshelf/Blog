const $=id=>document.getElementById(id);
const glyphs={
  map:'<rect x="3" y="9" width="6" height="6" rx="1.5"/><rect x="15" y="3" width="6" height="6" rx="1.5"/><rect x="15" y="15" width="6" height="6" rx="1.5"/><path d="M9 12h3m3-6h-3v12h3"/>',
  table:'<rect x="2.5" y="4" width="19" height="16" rx="2"/><path d="M3 9h18M3 14.5h18M10 9v11"/>',
  quiz:'<rect x="5" y="4.5" width="14" height="17" rx="2"/><rect x="9" y="2" width="6" height="5" rx="1.5" fill="var(--panel)"/><path d="m8.5 14 2.5 2.5 4.5-5"/>',
  print:'<path d="M6 9V3h12v6M6 17H3V9h18v8h-3M6 14h12v7H6zM17 11.5h1"/>',
  arrow:'<path d="M4 12h16m-6-6 6 6-6 6"/>',
  back:'<path d="M20 12H4m6-6-6 6 6 6"/>',
  external:'<path d="M14 3h7v7M21 3l-10 10M10 5H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5"/>',
  pointer:'<path d="M10 10 21 14l-5 2-2 5-4-11zM4 4l2.5 2.5M3 11h3M11 3v3M17 5l-2 2M5 17l2-2"/>',
  basket:'<path d="M3 10h18l-2 10H5zM7 10l4-7M17 10l-4-7M9 13v4M15 13v4"/>',
  close:'<path d="m6 6 12 12M18 6 6 18"/>',
  check:'<path d="m4 12 5 5L20 6"/>',
  database:'<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14a8 3 0 0 0 16 0V5M4 12a8 3 0 0 0 16 0"/>',
  scale:'<path d="M12 3v17m-5 1h10M3 7l18-2M6 7l-4 8a5 5 0 0 0 8 0L6 7Zm12-1-4 8a5 5 0 0 0 8 0l-4-8Z"/>',
  fork:'<rect x="9" y="2" width="6" height="6" rx="1.3"/><rect x="2" y="16" width="6" height="6" rx="1.3"/><rect x="16" y="16" width="6" height="6" rx="1.3"/><path d="M12 8v4m-7 4v-4h14v4"/>',
  restore:'<path d="M3 4v6h6M3 10a9 9 0 1 1 1 7m5-4 2.5 2.5 4-5"/>',
  mail:'<rect x="2" y="5" width="20" height="15" rx="2.5"/><path d="m3 7 8 6a2 2 0 0 0 2 0l8-6"/>',
  compass:'<circle cx="12" cy="12" r="9.6"/><path d="m17 7-3.1 6.9L7 17l3.1-6.9L17 7Z"/>',
  tip:'<path d="M9 18h6m-5 3h4M9 15c0-2-4-3-4-7a7 7 0 0 1 14 0c0 4-4 5-4 7z"/>'
};
const illustration='<svg class="illustration" viewBox="0 0 104 50" fill="none" stroke-width="2.1" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><g stroke="#abeddf" fill="#1c505f"><path d="M4 11v25a15 5.6 0 0 0 30 0V11"/><ellipse cx="19" cy="11" rx="15" ry="5.6"/><path d="M4 23a15 5.6 0 0 0 30 0"/></g><g stroke="#d6e7f5" fill="#284b68"><path d="M70 11v25a15 5.6 0 0 0 30 0V11"/><ellipse cx="85" cy="11" rx="15" ry="5.6"/><path d="M70 23a15 5.6 0 0 0 30 0"/></g><path stroke="#ffd198" d="M42 19h20l-5-5m5 16H42l5 5"/></svg>';

const refs={
  article:['JavaGuide 原文','https://javaguide.cn/distributed-system/distributed-transaction.html'],
  xa:['Seata XA','https://seata.apache.org/zh-cn/docs/dev/mode/xa-mode/'],
  at:['Seata AT','https://seata.apache.org/zh-cn/docs/dev/mode/at-mode/'],
  tcc:['Seata TCC','https://seata.apache.org/zh-cn/docs/dev/mode/tcc-mode/'],
  fence:['TCC 防悬挂','https://seata.apache.org/blog/seata-tcc-fence/'],
  saga:['Seata Saga','https://seata.apache.org/zh-cn/docs/dev/mode/saga-mode/'],
  mq:['RocketMQ 事务消息','https://rocketmq.apache.org/zh/docs/featureBehavior/04transactionmessage/'],
  out:['Transactional Outbox','https://microservices.io/patterns/data/transactional-outbox.html'],
  cap:['CAP FAQ','https://www.the-paper-trail.org/page/cap-faq/'],
  ec:['Eventually Consistent','https://15799.courses.cs.cmu.edu/fall2013/static/papers/p40-vogels.pdf']
};
const groups=[
  ['事务边界','database','#1c6181','#72a8c5','#e6f3fb'],
  ['一致性取舍','scale','#594b96','#a092cf','#f0edfc'],
  ['协调提交','fork','#965017','#dc995b','#fcf1dd'],
  ['预留与补偿','restore','#09675d','#5bafa0','#e1f4ee'],
  ['消息与通知','mail','#9f4054','#d98996','#fbe9ec'],
  ['方案选型','compass','#365d94','#7396cd','#e9effc']
];
// 每个条目依次给出导图标题、速记、问题、三条解释、示例以及延伸阅读。
const nodes=[
  ['本地事务','多次写入，一起提交','一个事务能管住哪些操作？',[
    '<b>看边界。</b>同一数据库事务中的几次写入，可以作为一个整体提交或回滚。',
    '<b>看结果。</b>把扣款和入账放进同一个事务，任一环节出错就回滚，避免钱只扣不加。',
    '<b>看范围。</b>若库存服务用自己的连接独立提交，订单库就无法替它回滚。'
  ],'同库时，可把建单和扣库存放在一起。若扣减影响了零行，应用要识别缺货并主动回滚。'],
  ['ACID','用数据库机制守住业务规则','四个字母各在保护什么？',[
    '<b>A 原子性。</b>变更全部生效或全部撤销。InnoDB 用 undo 日志撤销修改。',
    '<b>I 隔离性、D 持久性。</b>锁与多版本并发控制（MVCC）约束并发干扰，redo 日志帮助恢复已提交的变更。',
    '<b>C 一致性。</b>事务前后都应满足业务约束，需要应用逻辑与数据库机制共同保证。'
  ],'库存为零时，直接减一也可能成功提交。用“库存足够才扣减”的条件防止出现负库存。'],
  ['跨库写入','一次请求，多个提交点','为什么单靠本地事务不够？',[
    '<b>独立提交。</b>订单和库存各用一个数据库，可能一边成功、一边失败。',
    '<b>区分两类结果。</b>库存明确拒绝，业务可走取消流程。请求超时，只能确定调用方还没收到结果。',
    '<b>先定规则。</b>哪些数据必须一起生效？哪些状态可以先标成“处理中”，事后再核对？'
  ],'扣库存的响应丢了，库存可能已减。应按请求号查流水，避免换个新请求号再扣一次。'],
  ['强、弱与最终一致','何时能读到新值？','写入成功后，读者会看到什么？',[
    '<b>强一致（线性一致）。</b>写成功后，若没有新写入，后续读必须看到新值。',
    '<b>弱一致。</b>读取可能返回旧值，仅凭这一点不能推断多久能读到新值。',
    '<b>最终一致。</b>停止新写入且系统恢复正常后，各副本最终会收敛。定义本身没有固定的秒数。'
  ],'商品页可以短时显示旧库存。结算时仍应向库存服务确认能否扣减，不能只信商品页。',['ec']],
  ['CAP 与 BASE','网络分区时如何取舍？','节点之间失联时，还能保证什么？',[
    '<b>CAP。</b>发生网络分区（P）时，无法同时保证线性一致（C）与所有正常节点对请求都可用（A）。',
    '<b>BASE。</b>基本可用、软状态、最终一致。可让部分业务先继续，保留中间状态，再靠可靠流程收敛。',
    '<b>区分两个 C。</b>CAP 的 C 关注多副本读写的可见顺序，ACID 的 C 关注业务约束。'
  ],'最后一件商品的归属无法确认时，可以暂缓承诺发货。浏览和收藏仍可继续。',['cap']],
  ['刚性与柔性事务','统一决定，或事后补偿','是一起决定结果，还是允许暂时不一致？',[
    '<b>刚性。</b>多个资源共同服从一个提交或回滚决定。原文把 2PC、3PC 归为这类方案。',
    '<b>柔性。</b>允许部分步骤先提交，依赖预留、重试和补偿等手段，让业务最终达到可接受的状态。',
    '<b>注意。</b>原子提交本身不保证所有读者在同一瞬间看见全部变化。'
  ],'下单时可严格限制可售库存，发积分则允许延后。一个流程中的各环节可以采用不同策略。'],
  ['XA 与 2PC','接口规范与两阶段提交','谁发起、谁准备、谁作决定？',[
    '<b>XA 定义接口。</b>应用 AP 发起事务，事务管理器 TM 协调资源管理器 RM。数据库可以充当 RM。',
    '<b>2PC 准备阶段。</b>各 RM 记录必要信息并投票。赞成后仍未提交，需保留资源。',
    '<b>决议阶段。</b>全体赞成才可提交，否则回滚。TM 记录决定并通知各分支。'
  ],'订单库已准备，库存库因缺货投反对票。TM 决定回滚，订单库撤销尚未提交的订单。',['xa']],
  ['2PC 的阻塞','已准备，仍要等决定','为什么投了赞成票就不能随便退出？',[
    '<b>承诺。</b>投赞成票后，其他分支可能已收到提交指令。',
    '<b>阻塞。</b>若协调者失联，已准备的分支可能一直持锁等待最终决定。',
    '<b>恢复。</b>从持久化记录中查明全局决定，再补发执行指令。等待越久，吞吐量和可用性受影响越大。'
  ],'订单库已收到提交，库存库还在等。若库存库因超时自行回滚，就会留下有订单却没扣库存的结果。',['xa']],
  ['3PC 三阶段提交','增加预提交，仍有分区风险','多一个阶段能彻底消除阻塞吗？',[
    '<b>CanCommit。</b>先询问是否有能力执行。此时若收到拒绝，可在实际预操作前结束。',
    '<b>PreCommit → DoCommit。</b>收到肯定答复后安排预操作，最后再要求正式提交。',
    '<b>超时有条件。</b>按原文的简化模型，预提交前超时可中止，预提交后等待超时可能自行提交。'
  ],'网络分区时，一方收到中止指令，另一方可能超时提交。多一次通信仍有风险，工程上较少采用。'],
  ['Seata AT','先提交，按镜像自动补偿','一阶段已经提交，怎么撤销？',[
    '<b>一阶段。</b>代理记录修改前后的数据镜像。取得全局锁后，业务变更和 undo_log 在同一本地事务中提交。',
    '<b>二阶段。</b>成功则异步清日志。回滚时校验后镜像，按前镜像补偿。',
    '<b>适用边界。</b>需核查主键、SQL 支持、全局锁冲突和中间结果的可见性。'
  ],'库存 5 → 4，若当前仍是 4，可按记录恢复到 5。若已被其他写入改为 3，直接覆盖就可能丢失变更。',['at']],
  ['TCC','先预留，再确认或释放','三个动作为什么只有两条路径？',[
    '<b>Try 预留资源。</b>全部成功就 Confirm 确认使用，否则 Cancel 释放预留。',
    '<b>幂等重试。</b>按记录的决定重试，重复确认或取消都不能多扣、多退。',
    '<b>乱序防护。</b>Cancel 先到时，尚未预留，这叫空回滚。记录取消且不增加库存，再拒绝迟到的 Try，防止资源悬挂。'
  ],'余量 5 件，Try 后可售 4、冻结 1。Confirm 后可售 4、冻结 0。若改走 Cancel，则可售 5、冻结 0。',['tcc','fence']],
  ['Saga','逐步提交，失败逆序补偿','长流程执行到一半，怎么继续或退出？',[
    '<b>拆分长事务。</b>每步本地提交，结果可能已对外可见。用 Saga 日志保存进度。',
    '<b>向前恢复。</b>遇到暂时性错误，可对当前步骤做幂等重试，成功后继续。',
    '<b>反向恢复。</b>确定无法继续时，按依赖逆序补偿已生效的步骤。补偿也会失败，需重试和人工处理。'
  ],'订单成立 → 库存扣减 → 配送明确拒绝且未生效。可先返还库存，再取消订单。补偿会留下业务记录。',['saga']],
  ['本地消息表','业务与待发事件一起入库','如何避免订单已写入，事件却没发出？',[
    '<b>同一笔事务。</b>把订单和待发事件一起写入本地数据库，一起提交。',
    '<b>独立投递。</b>后台任务扫描待发事件，发给消息队列（MQ），确认成功后标记已发。队列暂不可用时先积压。',
    '<b>防重复。</b>发出后未标记就宕机，可能重发。消费端将去重和业务一起提交。'
  ],'订单已入库，积分服务只按事件 ID 发一次积分。还要监测积压、处理重试、核对漏发。原文以 QMQ 为例。',['out']],
  ['RocketMQ 事务消息','先发半消息，结果不明再回查','消息什么时候才对消费者可见？',[
    '<b>先发半消息。</b>生产者先把消费者看不到的消息交给 Broker（消息服务器），成功后才执行本地事务。',
    '<b>确认结果。</b>提交则可投递，回滚则撤销。结果不明时 Broker 回查生产者。',
    '<b>消费端。</b>要保证幂等并能重试。消息进入死信队列后需排查、补偿。'
  ],'订单已提交，确认消息时断网。生产者可在回查时按订单号核实结果。消息可见后，积分仍有可能发放失败。',['mq']],
  ['最大努力通知','失败重试，漏单靠对账','如何把已经确定的结果告知对方？',[
    '<b>先完成本地业务。</b>发起方可直接调用对方的接口通知结果，无须经过 MQ。',
    '<b>失败后重试。</b>可以固定重试间隔，也可逐步延长。接收方按业务单号去重。',
    '<b>仍未送达。</b>超过上限后告警，由接收方主动查单或双方对账，必要时人工修复。'
  ],'支付已成功，商户却没收到回调。可重发通知，商户再查支付结果，避免因为缺一条通知就重复收款。'],
  ['Seata 的四种模式','TC、TM、RM 如何分工？','框架的角色与事务方案有什么关系？',[
    '<b>TM 管边界。</b>事务管理器代表应用开启全局事务，并提出提交或回滚请求。',
    '<b>TC 管全局。</b>事务协调者维护全局与分支的状态，协调各分支执行最终决定。',
    '<b>RM 管分支。</b>资源管理器注册分支、上报状态，并按指令提交或回滚。'
  ],'Seata 可选 XA、AT、TCC、Saga 四种模式。看分支在等待、已经提交还是只做了预留，才能判断怎么恢复。',['xa','at','tcc','saga']],
  ['如何选型','看约束、链路和改造成本','四类业务需求，分别从哪里选起？',[
    '<b>严格约束。</b>优先用本地事务，必须跨库再评估 XA 支持和持锁成本。',
    '<b>允许补偿。</b>常规关系库写入可用 AT，能预留可选 TCC，长流程可用 Saga。',
    '<b>只需异步联动。</b>按消息队列依赖选择本地消息表或事务消息。只需回告结果可考虑最大努力通知。'
  ],'可售库存要求不能超卖，可用 TCC 预留。积分只需稍后到账，可把待发事件和订单写入同一事务。'],
  ['故障恢复','查状态、幂等重试、对账','调用超时，下一步应该做什么？',[
    '<b>先查事实。</b>用原请求号查分支状态，区分明确失败、已经成功和结果未知。',
    '<b>幂等重试。</b>用唯一键和状态检查确保同一请求多次执行，只产生一次效果。',
    '<b>异常处理。</b>持久化关键状态，设置重试上限和告警。长时间不一致时，对账识别差异并人工修复。'
  ],'发现订单仍在等待，库存流水已扣减。核对单号和数量后推进订单状态，无须再扣一遍库存。']
];
const intro=['订单写好了，库存扣了吗？','','扣库存的请求超时了，先查结果。',[
  '<b>已经扣减。</b>可能只是响应丢失。核对原请求号对应的扣减流水，推进订单，不重复扣减。',
  '<b>明确缺货。</b>按当前流程撤销未提交的变更，或把已创建的订单改成已取消，释放其他预留资源。',
  '<b>结果未知。</b>订单先保持处理中，继续查询或用同一个幂等键重试。久未解决时告警、对账。'
],'读每个方案时，先问三件事。哪一步已经提交？谁知道最终结果？失败后靠什么恢复？'];

const matrix=[
  ['XA / 2PC',6,'各库先准备，等全局决定后再提交。','未通过则统一回滚。已准备但结果未知时，等待或恢复决定。','持锁时间长，协调故障可能阻塞。','各库支持 XA，短事务需统一提交。'],
  ['3PC',8,'先询问，再预提交，最后正式提交。','按所在阶段处理超时，减少部分等待。','增加通信轮次，网络分区仍可能导致分歧。','理解协议的取舍，实际使用较少。'],
  ['Seata AT',9,'本地写入与 undo_log 一起提交。','校验后镜像，按前镜像生成补偿 SQL。','有全局锁与 SQL 限制，普通读可能看到中间结果。','常规关系库写入，希望少改业务代码。'],
  ['TCC',10,'Try 先预留。第二阶段确认使用或取消。','Cancel 释放预留。二阶段故障按已定结果重试。','要实现三种动作，处理幂等、空回滚和悬挂。','能冻结库存、余额或券的短流程。'],
  ['Saga',11,'拆成多个本地事务，每步直接提交。','暂时故障可继续重试。无法继续时逆序补偿。','中间结果可见，补偿也可能失败。','步骤多、耗时长，有业务逆操作。'],
  ['本地消息表',12,'本地同时写业务和待发事件，再异步投递。','投递失败可补发，重复投递由消费端去重。','要维护投递任务、重试、积压监控和对账。','队列暂时不可用，仍需接单。'],
  ['RocketMQ\n事务消息',13,'先发半消息，再按本地结果确认或撤销。','确认结果未知，由 Broker 回查生产者。消费失败另处理。','依赖半消息发送成功，还要实现可靠回查。','已有 RocketMQ，需要协调本地写入与发消息。'],
  ['最大努力通知',14,'业务先完成，再向对方发送结果。','定期或退避重试。仍失败就查单、对账。','通知可能丢失或重复，接收方需幂等。','支付回调、物流状态等结果通知。']
];
const compareTip='把同一笔订单拆开看。库存可用 TCC 预留，履约失败可用 Saga 补偿，发积分可走异步消息。选型前先明确每一步必须满足的业务规则。';
const questions=[
  ['扣库存的请求超时了，订单服务没有收到答复。第一步该做什么？',
   ['立刻把库存加回去','沿用原请求号查询扣减流水','换新请求号再扣一次'],1,
   '先查原请求的执行结果。','超时只说明没有收到答复。若其实已扣减，换号重试可能会扣两次。状态未明时保留处理中状态，再幂等重试或对账。',17],
  ['XA 分支已投赞成票，随后与协调者失联。能否到点自行回滚？',
   ['不能，先设法恢复全局决定','可以，超时代表所有分支都已失败','可以，回滚后其他分支会自动撤销'],0,
   '不能自行回滚。','别的分支可能已经收到提交决定。已准备的分支须查明并服从统一决定，因此可能一直持锁等待。',7],
  ['库存 5 件变成 4 件，本地变更和 undo_log 已一起提交。框架如何应对全局回滚？',
   ['还没有本地提交，等 XA 指令即可','无条件把当前库存写成 5 件','先核对后镜像，再用前镜像补偿'],2,
   '按 AT 的镜像补偿。','一阶段已本地提交。当前值仍与后镜像一致才可按前镜像恢复，若值已变化要处理冲突，不能直接覆盖。',9],
  ['库存服务先收到 Cancel，稍后才收到同一分支的 Try。如何处理？',
   ['先退一件，再让 Try 预留一件','记录取消，不退库存，拒绝迟到的 Try','Cancel 直接忽略，允许 Try 正常执行'],1,
   '记下取消，拒绝迟到的预留。','没做过 Try 就没有库存可退。记录取消状态可以阻止迟到的 Try 再冻结资源，同时处理空回滚和悬挂。',10],
  ['机票、酒店已订好，租车明确失败且没有扣款。若用 Saga 取消整趟行程，该怎么做？',
   ['先退租车费，再订一次酒店','回滚一笔尚未提交的跨库事务','先取消酒店，再退机票'],2,
   '逆序补偿已生效的步骤。','按预订的逆序处理，租车没有生效就无须退款。取消和退款都是新的业务动作，也要记录结果并支持幂等重试。',11],
  ['消息队列暂时不可用，仍需接单，恢复后再发积分。优先考虑哪种方案？',
   ['订单和待发事件在同一个本地事务提交','必须先成功发送半消息，再允许下单','只写订单，在内存中记住稍后发积分'],0,
   '用本地消息表。','先持久保存订单和事件，队列恢复后补发。积分服务按事件 ID 去重。常规 RocketMQ 事务消息流程要先成功发送半消息。',12]
];

const icon=name=>`<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">${glyphs[name]}</svg>`;
const link=(key,label=refs[key][0])=>`<a href="${refs[key][1]}" target="_blank" rel="noopener">${label}</a>`;
const num=n=>String(n).padStart(2,'0');
const style=i=>`--base-tone:${groups[i][2]};--wire:${groups[i][3]};--base-tint:${groups[i][4]}`;
document.querySelectorAll('[data-icon]').forEach(el=>el.insertAdjacentHTML('afterbegin',icon(el.dataset.icon)));
$('sources').innerHTML='延伸阅读 '+link('at','Seata AT')+link('saga','Saga')+link('mq','RocketMQ');
function buildTree(){
  let paths='',blocks='';
  groups.forEach(([name,ico],i)=>{
    const row=i%3, y=row*200+100, origin=300+(row-1)*34;
    const flip=i>=3?'translate(1000 0) scale(-1 1)':'';
    paths+=`<g style="${style(i)}" transform="${flip}">
      <path class="stem" d="M427 ${origin} C379 ${origin}, 407 ${y}, 345 ${y}"/>
      <path class="fork" d="M225 ${y}H190 M225 ${y} C201 ${y},216 ${y-66.667},190 ${y-66.667}
        M225 ${y} C201 ${y},216 ${y+66.667},190 ${y+66.667}"/>
    </g>`;
    const leaves=nodes.slice(3*i,3*i+3).map(([key,sub],j)=>
      `<button class="leaf" data-node="${i*3+j}" style="--index:${j}"><b>${key}</b><small>${sub}</small></button>`
    ).join('');
    blocks+=`<div class="branch ${i>2?'right':''}" role="group" aria-label="${name}" style="${style(i)};--row:${row}">
      <button class="topic" data-node="${i*3}" aria-label="${name}，从第一个知识点开始"><span class="flex">${icon(ico)} ${num(i+1)}</span><b>${name}</b></button>
      ${leaves}</div>`;
  });
  $('tree').innerHTML=`<svg class="wires" viewBox="0 0 1000 600" preserveAspectRatio="none" aria-hidden="true">${paths}</svg>
    <button class="root" data-node="-1">${illustration}<b>分布式事务</b><small>跨库写入如何协调？</small></button>${blocks}`;
}
function buildTable(){
  const heads=['方案','何时生效','失败后怎么办','主要代价','适用场景'];
  const cols=[14,20,23,22,21].map(n=>`<col style="width:${n}%">`).join('');
  const rows=matrix.map(([key,n,...fields])=>`<tr style="${style(Math.floor(n/3))}">
    <td><button data-node="${n}">${key.replace('\n','<br>')}${icon('external')}</button></td>
    ${fields.map((cell,i)=>`<td data-label="${heads[i+1]}">${cell}</td>`).join('')}</tr>`).join('');
  $('comparison').innerHTML=`<table aria-label="八种分布式事务方案对比"><colgroup>${cols}</colgroup><thead><tr>${heads.map(h=>`<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table><p class="guide">${icon('tip')}${compareTip}</p>`;
}
function showTab(id){
  document.querySelectorAll('.tab').forEach(btn=>{
    const panel=$(btn.getAttribute('aria-controls'));
    panel.hidden=panel.id!==id;
    btn.setAttribute('aria-pressed',String(!panel.hidden));
  });
  window.scrollTo(0,0);
}
function read(n){
  const i=Math.max(0,Math.floor(n/3));
  const [title,,lead,steps,ex,extra=[]]=n<0?intro:nodes[n];
  const dialog=$('reader');
  dialog.setAttribute('style',style(i));
  $('chapter').innerHTML=n<0?icon('basket')+'下单案例':`${icon(groups[i][1])}${num(i+1)}　${groups[i][0]}　·　${n%3+1} / 3`;
  $('note').innerHTML=`<h2 id="noteTitle">${title}</h2>
    <p class="lead">${lead}</p>
    <ol class="steps">${steps.map(s=>`<li class="step"><div>${s}</div></li>`).join('')}</ol>
    <div class="example"><b>${n<0?'读图提示':'举个例子'}</b>${ex}</div>
    <div class="guide">${['article',...extra].map(k=>link(k)).join('')}</div>`;
  const prior=n<0?'':`<button class="more" data-node="${n-1}">${icon('back')}${n?'上一点':'案例'}</button>`;
  const next=n===nodes.length-1?'<button class="btn solid" data-go="compare">方案对比</button>':
    `<button class="btn solid" data-node="${n+1}">${n===-1?'开始学习':n%3===2?'下一分支':'下一点'}${icon('arrow')}</button>`;
  $('pager').innerHTML=`${prior}<button class="more" data-dismiss>返回${!$('map').hidden?'导图':!$('quiz').hidden?'自测':'对比'}</button>${next}`;
  if(!dialog.open)dialog.showModal();
  dialog.querySelector('.close').focus({preventScroll:true});
  dialog.scrollTop=0;
}
let current=0, answers=[];
function renderQuiz(){
  const status=answers.filter((v,i)=>v===questions[i][2]).length;
  const size=questions.length;
  const track=`<div class="track"><span style="width:${answers.length/size*100}%"></span></div>`;
  if(current===size){
    const missed=questions.map((q,i)=>answers[i]!==q[2]?i:-1).filter(i=>i!==-1);
    const review=missed.map(i=>{
      const [q,,,tip,ex,n]=questions[i];
      return `<div class="review"><b>${num(i+1)}　${q}</b><p>${tip}${ex}</p><button class="more" data-node="${n}">回顾 ${nodes[n][0]}${icon('arrow')}</button></div>`;
    }).join('');
    $('qa').innerHTML=track+`<div role="status"><div class="status">答对 ${status} / ${size} 题</div>
      <h3 class="prompt">${missed.length?'再看看这几个容易混淆的地方':'全部答对了！'}</h3></div>
      ${review||'<p>试着合上导图，用自己的话讲讲 XA、AT、TCC 和 Saga 分别在什么时候提交、什么时候补偿。</p>'}
      <div class="qFooter"><button class="btn" data-go="map">回到导图</button><button class="btn solid" data-restart>再练一次</button></div>`;
    return;
  }
  const [q,choices,correct,tip,ex,n]=questions[current];
  const selection=answers[current],done=selection!==undefined,right=selection===correct;
  const letters='ABC';
  const opts=choices.map((s,i)=>{
    const state=done?(i===correct?'correct':i===selection?'wrong':''):'';
    return `<button class="choice ${state}" data-choice="${i}" ${done?'disabled':''}><span>${letters[i]}</span>${s}${state?icon(state==='correct'?'check':'close'):''}</button>`;
  }).join('');
  const result=done?`<div class="feedback" role="status"><strong class="${right?'':'revise'}">${right?'答对了':'你选了 '+letters[selection]+'，正确答案是 '+letters[correct]}。${tip}</strong>${ex}</div>
    <div class="qFooter"><button class="more" data-node="${n}">回顾 ${nodes[n][0]}${icon('arrow')}</button>
    <button class="btn solid" data-next>${current===size-1?'查看结果':'下一题'}${icon('arrow')}</button></div>`:'';
  $('qa').innerHTML=track+`<div class="status">第 ${current+1} 题，共 ${size} 题<span>已答对 ${status} 题</span></div><h3 class="prompt">${q}</h3>${opts}${result}`;
}

function buildPrint(){
  const logo=document.querySelector('.brand svg').outerHTML;
  const sheet=(n,title,hint,inner,extras=[])=>`<section class="sheet">
    <header class="printHead"><h2 class="printTitle">${logo}${title}</h2><p>${hint}</p></header>
    ${inner}<div class="folio"><div>${link('article','据 JavaGuide《分布式事务解决方案详解》整理 · Guide')}${extras.map(k=>link(k)).join('')}</div><b>分布式事务　 /　 ${num(n)}　/　06</b></div>
  </section>`;
  const group=i=>{
    const items=nodes.slice(3*i,3*i+3).map(([title,sub,,steps,ex])=>
       `<div class="pnode"><div class="rubric">${title}<span>${sub}</span></div>${steps.map(s=>`<p>${s}</p>`).join('')}<p class="pex"><b>例</b>${ex}</p></div>`).join('');
    return `<section class="printGroup" style="${style(i)}"><h3>${icon(groups[i][1])} ${num(i+1)}　${groups[i][0]}</h3>${items}</section>`;
  };
  const quiz=`<div class="quizHead"><span>场景</span><span>判断与理由</span></div>`+
    questions.map(([q,,,tip,ex],i)=>`<div class="questionRow"><strong><span>${num(i+1)}</span>${q}</strong><p><b>${tip}</b>${ex}</p></div>`).join('');
  $('print').innerHTML=
    sheet(1,'分布式事务 · 思维导图','订单已创建，扣库存却超时了。谁知道结果，失败后又该怎样恢复？',
      `<div class="diagram">${$('tree').innerHTML}</div>`)+
    sheet(2,'从本地事务到跨库写入','先画出提交边界，再决定哪些环节可以暂时不一致。',`<div class="duo">${group(0)+group(1)}</div>`,['cap','ec'])+
    sheet(3,'提交、预留与补偿','判断失败后怎么处理，先看本地事务有没有提交。',`<div class="duo">${group(2)+group(3)}</div>`,['xa','at','tcc','saga'])+
    sheet(4,'异步消息与业务选型','消息能被投递，和下游已经处理成功，是两件事。',`<div class="duo">${group(4)+group(5)}</div>`,['mq','out'])+
    sheet(5,'八种方案怎么选？','从提交时机、失败处理和代价三个角度比较。',$('comparison').innerHTML,['at','mq'])+
    sheet(6,'情景自测','遮住右栏，先说出你的判断，再核对理由。',quiz,['fence','out']);
}
buildTree();
buildTable();
renderQuiz();
buildPrint();
const reader=$('reader');
reader.addEventListener('click',e=>{
  if(e.target!==reader)return;
  const r=reader.getBoundingClientRect();
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) reader.close();
});
document.addEventListener('click',e=>{
  const b=e.target.closest('button');
  if(!b||b.disabled)return;
  const d=b.dataset;
  if(b.classList.contains('tab'))return showTab(b.getAttribute('aria-controls'));
  if(b.id==='printBtn')return window.print();
  if(b.classList.contains('close')||'dismiss' in d)return reader.close();
  if('node' in d)return read(Number(d.node));
  if(d.go){reader.close();return showTab(d.go)}
  if('choice' in d && answers[current]===undefined){
    answers[current]=Number(d.choice);
    renderQuiz();
    $('qa').querySelector('[data-next]').focus({preventScroll:true});
    $('qa').querySelector('.qFooter').scrollIntoView({block:'nearest'});
    return;
  }
  if('next' in d)current++;
  else if('restart' in d){current=0;answers=[]}
  else return;
  renderQuiz();
  window.scrollTo(0,0);
  $('qa').querySelector('button').focus({preventScroll:true});
});

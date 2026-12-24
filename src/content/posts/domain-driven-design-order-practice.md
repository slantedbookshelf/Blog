---
title: "DDD 架构详解：从订单建模到聚合、事务与事件"
description: "用订单支付与取消的冲突讲清领域驱动设计，覆盖限界上下文、聚合与值对象、Java 代码分层、乐观锁、幂等、Outbox 和渐进式重构。"
pubDate: 2026-11-29
category: "Backend"
categories: ["Java 后端"]
tags: ["DDD", "系统设计", "Java", "架构", "实战"]
---

一笔订单快到支付截止时间。用户已经付款，支付平台的回调却在超时任务之后才到达。如果超时任务写入 `CANCELLED`，回调又把状态覆盖成 `PAID`，库存可能早已释放。如果回调看到订单取消就直接退出，用户可能已经被扣款，却没有收到商品或退款。

解决这个问题，需要先确定订单、支付与库存各自掌握什么事实，以及谁有权决定下一步。DDD（Domain-Driven Design，领域驱动设计）把这些业务判断落实到模型、模块边界和代码里。下面用一个简化的电商订单走完整条链路。这里约定一笔订单只接受一笔全额支付，取消后的迟到支付进入退款处理，不重新打开订单。

## 一、战略设计：先确定每个模型的适用范围

### 通用语言要能说清具体操作

订单团队先和业务人员对齐这几个词。

| 词语 | 在这个例子中的含义 | 代码中的表达 |
| --- | --- | --- |
| 待支付 | 订单已确认价格，仍可接受一笔有效支付 | `AWAITING_PAYMENT` |
| 支付已入账 | 支付上下文确认某笔交易成功 | `PaymentCaptured` |
| 确认收款 | 订单核对交易和金额后，接受该笔付款 | `order.confirmPayment(...)` |
| 超时取消 | 支付截止后，待支付订单进入取消状态 | `order.expireAt(now)` |
| 迟到支付 | 收到支付成功事实时，订单已取消 | `LATE_PAYMENT` |

区分「支付已入账」和「订单确认收款」很重要。前者是支付系统掌握的事实，后者还取决于订单金额和当前状态。把术语用在业务讨论、接口契约、方法名和测试里，团队对规则有分歧时，往往能从一个具体场景找到分歧。DDD 把在一个限界上下文内共用的这套词汇称为通用语言（Ubiquitous Language）。 [Eric Evans《DDD Reference》](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf)

### 子域与限界上下文回答不同的问题

**子域（Subdomain）**是业务问题的一部分，例如订单管理、库存管理、收款。可以按业务重要性决定投入。对一家靠复杂履约承诺竞争的电商，订单与履约规则可能是核心子域，运营通知可能是支撑子域，通用身份认证则可能采用成熟产品。换成支付公司，收款和清结算就可能是核心子域。

**限界上下文（Bounded Context）**规定模型在哪个范围内成立。订单上下文的 `Order` 有成交价格、明细和订单状态。库存上下文只需要商品号、数量和库存预留单。支付上下文关心交易号、实收金额和退款状态。三者可以共享订单号作为业务关联，但各自在自己的模型里解释它。一个子域可以因历史系统或团队边界而由多个上下文实现。这些上下文也可以先在一个模块化单体里运行。 [Martin Fowler《Bounded Context》](https://martinfowler.com/bliki/BoundedContext.html)

### 上下文映射要标出谁提供事实

```text
商品目录 ── 商品信息 ────────────→ 订单
支付 ───── PaymentCaptured ───────→ 订单
订单 ───── 请求预留 / 释放库存 ───→ 库存
订单 ───── OrderPaymentConfirmed ─→ 履约
```

箭头表示数据或消息的流向。商品改名、调价时，订单仍能展示成交时的名称和单价，因为成交快照由订单保存。支付渠道的 `trade_status=SUCCESS` 先在支付边界转换成明确的交易事实，再交给订单。遇到外部模型和本地模型语义差别较大时，可以用防腐层（Anti-Corruption Layer）做翻译，例如集中处理渠道交易状态、金额单位和交易号格式。 [Eric Evans《DDD Reference》](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf)

## 二、战术设计：用业务不变量划聚合

业务不变量是一次业务变更完成后必须成立的条件。在本例中，待支付订单至少有一条明细，总价由成交快照确定。确认收款时，实收金额和币种必须与订单一致。已经取消的订单不能再次进入已支付状态。

| 模式 | 在订单模型里的应用 |
| --- | --- |
| 实体（Entity） | `Order` 由订单号识别。状态从待支付变为已支付，仍是同一笔订单。 |
| 值对象（Value Object） | `Money` 由金额和币种共同决定，可用不可变对象表达。 |
| 聚合（Aggregate） | 订单和成交明细在一个一致性边界内变更。 |
| 聚合根（Aggregate Root） | `Order` 是写入入口，由它检查收款和取消的合法性。 |
| 仓储（Repository） | `OrderRepository` 按订单号取回或保存聚合，调用方无需关心底层有几张表。 |
| 工厂（Factory） | 创建待支付订单时统一计算总价、冻结明细并校验字段。简单时由静态工厂方法承担。 |
| 领域服务（Domain Service） | 例如根据购物篮与促销规则计算报价。规则具有独立的业务含义，难以自然归给单个实体时，可以把它建成领域服务。 |
| 领域事件（Domain Event） | `OrderPaymentConfirmed` 表达订单确认了付款，记录的是已经发生的业务事实。 |

示例中订单明细只保存成交快照，后续没有单独的身份和生命周期，所以可以用不可变值对象。如果后续需求允许对某条明细逐项退货、追踪处理状态，就应重新判断它是否需要独立的明细 ID，甚至是否存在另一个退货聚合。

库存预留与支付交易各有独立的生命周期。把它们都装进 `Order` 会扩大对象加载范围和并发争用，还会掩盖跨系统失败。订单用 ID 引用它们，通过明确的契约协作。选择聚合范围时，可以直接问业务人员：「这两项变化必须同时成功吗？如果先成功一项，界面能否显示处理中？失败后该怎么补偿？」 [Eric Evans《DDD Reference》](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf)

## 三、用 Java 实现订单聚合

下面是一组可放在同一个源文件中编译的 Java 17 类型。金额按币种的最小单位存为整数。以人民币为例，`12900` 表示 129 元。折扣分摊、税额舍入和汇率兑换需要另外制定规则，此处只计算成交单价乘数量。

```java
import java.time.Instant;
import java.util.Currency;
import java.util.List;
import java.util.Objects;
import java.util.Optional;

record Money(long minorUnits, Currency currency) {
    Money {
        Objects.requireNonNull(currency);
        if (minorUnits < 0) {
            throw new IllegalArgumentException("金额不能为负");
        }
    }

    Money plus(Money other) {
        if (!currency.equals(other.currency())) {
            throw new IllegalArgumentException("币种不一致");
        }
        return new Money(Math.addExact(minorUnits, other.minorUnits()), currency);
    }

    Money times(int quantity) {
        return new Money(Math.multiplyExact(minorUnits, quantity), currency);
    }
}

record OrderLine(String sku, Money unitPrice, int quantity) {
    OrderLine {
        Objects.requireNonNull(sku);
        Objects.requireNonNull(unitPrice);
        if (sku.isBlank() || quantity <= 0) {
            throw new IllegalArgumentException("商品编号和购买数量无效");
        }
    }
}

record OrderPaymentConfirmed(
    String orderId, String paymentId, Money amount, Instant occurredAt
) {}

final class Order {
    enum Status { AWAITING_PAYMENT, PAID, CANCELLED }

    private final String id;
    private final List<OrderLine> lines;
    private final Money total;
    private final Instant paymentDeadline;

    private Status status = Status.AWAITING_PAYMENT;
    private String acceptedPaymentId;

    private Order(String id, List<OrderLine> lines, Instant paymentDeadline) {
        this.id = Objects.requireNonNull(id);
        this.lines = List.copyOf(lines);
        this.paymentDeadline = Objects.requireNonNull(paymentDeadline);
        if (id.isBlank()) {
            throw new IllegalArgumentException("订单号不能为空");
        }
        if (this.lines.isEmpty()) {
            throw new IllegalArgumentException("订单至少需要一条明细");
        }
        Currency currency = this.lines.get(0).unitPrice().currency();
        Money sum = new Money(0, currency);
        for (OrderLine line : this.lines) {
            sum = sum.plus(line.unitPrice().times(line.quantity()));
        }
        this.total = sum;
    }

    static Order place(String id, List<OrderLine> lines, Instant paymentDeadline) {
        return new Order(id, lines, paymentDeadline);
    }

    Optional<OrderPaymentConfirmed> confirmPayment(
        String paymentId, Money received, Instant now
    ) {
        Objects.requireNonNull(paymentId);
        Objects.requireNonNull(received);
        Objects.requireNonNull(now);
        if (paymentId.isBlank()) {
            throw new IllegalArgumentException("交易号不能为空");
        }
        if (!total.equals(received)) {
            throw new IllegalStateException("实收金额或币种不匹配");
        }
        if (status == Status.PAID && paymentId.equals(acceptedPaymentId)) {
            return Optional.empty();
        }
        if (status != Status.AWAITING_PAYMENT) {
            throw new IllegalStateException("订单当前状态无法接受此笔付款");
        }
        status = Status.PAID;
        acceptedPaymentId = paymentId;
        return Optional.of(new OrderPaymentConfirmed(id, paymentId, received, now));
    }

    boolean expireAt(Instant now) {
        Objects.requireNonNull(now);
        if (status != Status.AWAITING_PAYMENT || now.isBefore(paymentDeadline)) {
            return false;
        }
        status = Status.CANCELLED;
        return true;
    }

    Status status() {
        return status;
    }
}
```

`confirmPayment()` 表达业务动作，调用者无法直接执行 `setStatus(PAID)`。订单先校验金额，再区分第一次确认、同笔交易重放，以及已取消或已经接受其他交易的情形。示例用异常表达拒绝，正式应用可以定义可区分的错误类型或返回明确结果，以便把金额异常、迟到支付与重复通知送到各自的处理流程。

这里的截止时间用于决定超时任务何时有资格取消。确认收款根据订单当前状态裁决。因此，截止时间已过但超时任务尚未成功取消时，订单仍可能接受付款。如果业务要求「以平台入账时间为准」或「过期后无条件拒付」，就要明确比较哪个时间字段，并为迟到通知、平台时钟偏差和退款行为补充测试。截止时间的业务语义应写进用例，避免被线程调度偶然决定。

## 四、分层架构：谁编排，谁做判断

下面是一种按业务模块组织的目录。每个模块按需区分应用、领域和适配器。

```text
order/
  domain/             Order、Money、OrderPaymentConfirmed
  application/        ConfirmPayment、ExpireOrder、OrderRepository
  adapter/in/         HTTP 接口、支付事件消费者、超时任务
  adapter/out/        数据库仓储、Outbox 写入、支付消息翻译
payment/
inventory/
fulfillment/
```

| 位置 | 负责的事 | 订单中的例子 |
| --- | --- | --- |
| 入站适配器 | 处理外部协议与输入形状 | 完成渠道验签，把回调转换为支付上下文的输入 |
| 应用层 | 编排用例、划定事务、协调返回与错误处理 | 加载订单、调用确认收款、保存聚合和待发布事件 |
| 领域层 | 表达业务状态与不变量 | 订单只接收一笔金额与币种匹配的支付 |
| 出站适配器 | 将内部接口接到基础设施 | 用 SQL 保存聚合，为库存服务翻译消息格式 |

应用层和领域层通过内部定义的接口描述需要什么，数据库或消息实现由适配器提供。接口放在领域层还是应用层，可以按实际使用者决定。在本例中只有应用层加载订单，所以仓储接口放在应用层。领域对象不必知道 SQL、HTTP 或消息客户端。这个依赖方向也让单元测试可以用普通 Java 构造订单并验证状态转换。 [Alistair Cockburn《Hexagonal Architecture》](https://alistair.cockburn.us/hexagonal-architecture)

数据库记录可以用独立的持久化模型映射，也可在模型简单时采用轻量映射。加载已有订单时，应还原持久化的状态、金额快照和已接受的交易号。重建过程不要再次执行下单逻辑，也不要因读取而发布「订单已创建」事件。

支付成功通知进入订单模块后，应用层按下面的次序工作。源消息携带已经过支付上下文核验的订单号、交易标识和金额。

```text
处理 PaymentCaptured（一个订单库事务）
  按消息 ID 登记本次消费。已处理则结束
  读取订单聚合与版本
  请求聚合确认收款
    首次确认 → 按版本保存订单，写入 OrderPaymentConfirmed 待发布记录
    已确认同一笔交易 → 保留已有状态
    迟到支付或收款异常 → 写入可追踪的退款或对账任务
  提交事务，随后确认已消费源消息
```

其中 `ConfirmPayment` 是要求订单执行一次判断的命令，`OrderPaymentConfirmed` 是判断成功后产生的事件。命令可能被拒绝，事件名称描述已经发生的结果。把两者区分开，履约模块只需监听确认结果，无需重新解释支付渠道回调。

## 五、事务与并发：聚合的规则需要数据库保护

聚合能保证本次调用对内存对象所做的状态判断，但两台服务实例可能同时读到同一版本。假设超时任务和支付回调都读到 `version=7`、状态为待支付，则可以用版本号做乐观锁。

```sql
UPDATE orders
SET status = :new_status,
    accepted_payment_id = :payment_id,
    version = version + 1
WHERE id = :order_id AND version = :loaded_version;
```

其中一个写入影响一行后，另一个写入影响零行。应用层回滚失败事务，在有界重试中重新加载聚合并重新应用业务命令。此时结果由最新状态决定。

| 谁先提交 | 另一方重新加载后的行为 |
| --- | --- |
| 支付确认先提交 | 超时任务读到已支付，不再取消。 |
| 超时取消先提交 | 支付处理读到已取消，记录迟到支付，后续发起退款。 |
| 同一笔支付先提交 | 重放看到同一交易已确认，返回既有结果，无需再写确认事件。 |

如果订单和明细分表，更新版本和写入涉及的明细应处于同一个本地事务。跨聚合的一次业务流程可以由多个本地事务组成。若两个独立记录长期必须在同一次操作中满足同一个强约束，先重新检查聚合划分和数据库约束。聚合属于业务一致性设计，数据库事务则是兑现一致性的具体手段。

### 幂等要覆盖两种重复

**消息重复**可以用 `(consumer, event_id)` 唯一约束去重。去重记录和订单写入应在同一个事务中提交。如果订单保存失败，去重记录也随事务回滚，以便消息重放时仍能处理。

**业务重复**还可能来自两条不同消息，例如支付平台用不同通知 ID 发送同一个渠道交易号。这时订单用上面代码里的 `acceptedPaymentId` 识别已经确认收款的交易。若支付交易必须在全局只归属一笔订单，支付上下文还要在持久化层约束「渠道 + 交易号」的唯一性，并校验交易对应的订单。订单对象只能看到自己的状态。

每次重试仍使用同一业务标识。金额不符、订单已取消等业务拒绝应记录处理结果并进入对账或退款分支，避免把它们当作数据库超时反复重试。

## 六、领域事件、Outbox 与跨服务补偿

`OrderPaymentConfirmed` 在领域代码里说明发生了什么。对外发布时，应用可以映射成独立版本化的消息，只包含下游需要的字段，例如 `eventId`、`orderId`、`occurredAt`、`schemaVersion`。这样，订单聚合的代码重构可以独立于跨服务契约演进。

当订单写入和消息代理提交属于两个独立操作，先提交数据库再发消息会留下崩溃窗口。使用事务性 Outbox 时，在更新订单的同一个本地事务里写入待发布记录。

```text
订单事务
  读取订单与版本 → 校验并更新聚合 → 保存订单 → 写入 Outbox
  提交成功

投递进程
  读取已提交的 Outbox → 发布到消息代理 → 记录投递结果

履约消费者
  校验消息版本 → 检查 eventId → 创建履约任务 → 提交本地事务
```

投递进程可能在发出消息后、标记成功前退出，因此消费者仍需要幂等。对同一订单有顺序要求时，可以把订单号作为消息路由键，同时让投递进程按顺序发布同一个订单的事件，消费者按聚合版本或业务状态处理迟到事件。上线后应监控待投递数量、最老消息积压时间和无法自动重试的消息。 [Chris Richardson《Transactional Outbox》](https://microservices.io/patterns/data/transactional-outbox.html)

跨系统流程还要决定怎样结束失败。比如库存预留成功后支付超时，系统需要释放预留。在订单取消之后收到已经扣款的事实，则要发起退款。退款本身是另一项可能失败的业务操作，可以设置「退款中」、用稳定退款单号保证重试幂等，并在超过重试上限后进入人工处理。当流程跨多个本地事务且需要可靠协调时，可以用 Saga 表达步骤与补偿。 [Chris Richardson《Saga》](https://microservices.io/patterns/data/saga.html)

## 七、查询、测试与渐进落地

订单列表通常只需要订单号、支付状态、应付金额与创建时间。用查询 SQL 或只读 DTO 直接返回需要的数据即可。写入仍通过订单聚合。需要长期独立演进读写模型时，可以进一步引入 CQRS。事件溯源则把事件序列作为状态的持久化来源。本例使用当前状态表和 Outbox，仍可以发布领域事件。 [Martin Fowler《CQRS》](https://martinfowler.com/bliki/CQRS.html)

### 先测能触发争议的场景

| 层次 | 要覆盖的实例 |
| --- | --- |
| 领域单元测试 | 空明细拒绝下单。正确收款只产生一次事件。错误币种或金额保持待支付。到期前取消无效。 |
| 应用测试 | 处理重复消息时无需重复入账。迟到支付转退款流程。业务拒绝与可重试故障走各自的分支。 |
| 持久化集成测试 | 两个独立事务同时读到相同版本，只有一个版本更新成功。订单写入或 Outbox 写入失败时两者一起回滚。 |
| 消费者与契约测试 | 同一事件被重复投递时只创建一个履约任务。旧版消费者可按已约定的兼容规则读取消息。 |

### 从已有 CRUD 系统迁移

1. **挑一个常出错的命令。** 例如支付确认频繁出错，就收集支付回调、定时任务和后台操作中所有能写订单状态的路径。
2. **把验收规则写成例子。** 与业务人员定好过期、重付、少付和退款的语义，先覆盖现有行为和准备修正的行为。
3. **提取最小聚合。** 把状态迁移、金额比较和交易号检查收拢到订单模型，让 HTTP、任务和消息入口调用同一个应用用例。
4. **在真实存储中验证并发。** 把版本检查放在 SQL 条件里，用两个实际事务验证竞争，再检查旧数据能正确还原。
5. **按下游需求接入事件。** 履约需要可靠地感知付款时，再做版本化消息、Outbox 和幂等消费。简单查询可以继续使用现有查询路径。

配置字典、基础资料维护等主要由字段校验构成的功能，保留直接的事务脚本通常更容易维护。遇到一个业务动作需要同时解释多种状态、竞争写入、重放和失败补偿时，把规则集中在领域模型更容易测试和演进。回到开头那笔订单，设计是否清楚，看的是团队能否回答三个问题：**谁有权确认订单收款，两个实例竞争时哪条状态能提交，已经扣款却取消的订单如何完成退款。**

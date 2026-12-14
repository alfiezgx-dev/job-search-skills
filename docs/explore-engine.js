// Both the offline page and the Node tests use this file. Only the action
// can be confirmed. The roles and fictional work samples are for exploration.
(function () {
  'use strict'

  const families = {
    urgency: {
      title: ['Prioritising work', '判断轻重缓急'],
      action: ['I chose what went first based on urgency.', '我根据紧急程度决定先处理哪件事。'],
      question: ['Who chose the order, and what guided that choice?', '当时谁决定先后顺序？依据是什么？'],
      bullet: ['Prioritised work by urgency.', '按紧急程度安排工作顺序。'],
      limit: ['This leaves open who set the criteria or whether deadlines were met.', '还不清楚谁制定了判断标准，也无法确定是否按时完成。'],
      near: ['Service desk coordinator', '服务台协调员'],
      far: ['Print production scheduler', '印刷排产员'],
      bridge: ['When several jobs share a press, the scheduler works back from courier pickups to decide what runs first.', '几批订单共用一台印刷机时，排产员要从快递取件时间往前推，决定先印哪批。'],
      challenge: ['A printer may ask how you spot a missed pickup even when the most urgent job goes first.', '印刷厂可能会问，即使先印最急的一批，你怎么判断来不来得及交货？'],
      trial: ['Take 20 minutes to plan one press starting at 9 am with no setup time. Badges take 10 minutes and leave at 9:15. Flyers take 20 and leave at 9:40. Menus take 15 and leave at 10. List finish times, then delay the start by 10 minutes.', '用 20 分钟给一台印刷机排产。早上 9 点开机，无需调机。胸牌印 10 分钟，9 点 15 分取。传单印 20 分钟，9 点 40 分取。菜单印 15 分钟，10 点取。列出完工时间，再把开机时间推迟 10 分钟重排。'],
      check: ['Badges, flyers and menus finish at 9:10, 9:30 and 9:45. With the delay, flag the badges as late even if they go first.', '依次印胸牌、传单和菜单，可在 9 点 10 分、9 点半和 9 点 45 分完工。推迟开机后，即使先印胸牌也会迟交，要标出来。']
    },
    checking: {
      title: ['Checking for discrepancies', '核对差异'],
      action: ['I checked details against a reference.', '我对照资料核对了具体信息。'],
      question: ['What did you compare, if anything?', '当时你对照了哪些信息？'],
      bullet: ['Checked details against a reference for discrepancies.', '对照参考资料核查信息是否一致。'],
      limit: ['A comparison alone cannot establish which source was right or who corrected it.', '光凭核对还无法判断哪一方准确，也无法说明谁做了更正。'],
      near: ['Records clerk', '档案文员'],
      far: ['Museum collections assistant', '博物馆藏品助理'],
      bridge: ['Before moving an exhibit, a collections team checks object tags against the register so a case number mix-up can be investigated.', '展品移交前，馆员要把藏品标签和登记册逐一核对，发现展柜编号不一致时再查原因。'],
      challenge: ['A museum may ask how you preserve the original entries when two sources disagree.', '博物馆可能会问，两份记录有出入时，你会怎样保留原始信息？'],
      trial: ['Spend 20 minutes making a discrepancy log. The register puts A7 in case 4 and B2 in case 9. Tags show A7 in 6, B2 in 9 and C5 in 3. Record both sources and what needs review.', '用 20 分钟做一份差异表。登记册上，A7 在 4 号柜，B2 在 9 号柜。标签显示 A7 在 6 号柜，B2 在 9 号柜，C5 在 3 号柜。保留两边的信息，标明哪些需要复核。'],
      check: ['B2 matches. A7 has conflicting case numbers. C5 has no register entry. If you picked a correct case for A7, reopen it for review.', 'B2 一致。A7 的展柜编号有冲突。C5 缺少登记记录。如果你替 A7 选定了一个柜号，改成待核实。']
    },
    teaching: {
      title: ['Teaching a task', '教人操作'],
      action: ['I showed someone how to do a task.', '我给别人示范了如何完成一项操作。'],
      question: ['What part of the task, if any, did you demonstrate?', '哪些步骤是你亲自示范的？'],
      bullet: ['Demonstrated how to carry out a task.', '向他人示范具体操作步骤。'],
      limit: ['The example leaves open whether the learner could repeat the task alone or who designed the lesson.', '还不清楚对方能否独立完成，也不知道谁设计了教学内容。'],
      near: ['Training assistant', '培训助理'],
      far: ['Digital skills tutor', '社区数字技能讲师'],
      bridge: ['A community centre may need someone to demonstrate an unfamiliar booking screen and let a visitor try a second booking alone.', '社区中心可能需要有人演示陌生的预约界面，再让来访者自己试约一次。'],
      challenge: ['A tutor may need to spot where a learner gets stuck without taking over the screen.', '讲师还要能看出学员卡在哪一步，并让学员自己继续操作。'],
      trial: ['In 20 minutes, sketch a booking screen with “Choose day”, “Choose time” and “Confirm”. It shows a code only after confirmation. Script a demo for Monday at noon, then give a learner a fresh task for Tuesday at 3 pm.', '用 20 分钟画一张预约界面草图，包含“选日期”“选时间”和“确认”。确认后才会出现预约码。写出周一中午的示范步骤，再设计一道让学员独立预约周二下午 3 点的练习。'],
      check: ['Cover your demo. Does the practice prompt leave the clicks to the learner? A Tuesday 3 pm booking with a code shows completion.', '遮住示范步骤。练习有没有让学员自己决定点哪里？看到周二下午 3 点的预约和预约码，才算完成。']
    },
    scheduling: {
      title: ['Scheduling', '安排时间'],
      action: ['I arranged time slots for people or activities.', '我为人员或活动安排了具体时段。'],
      question: ['Which times, if any, did you choose yourself?', '哪些时段是你亲自安排的？'],
      bullet: ['Arranged time slots for planned work.', '为计划中的工作安排具体时段。'],
      limit: ['This leaves open whether you set staffing levels or controlled the budget.', '还无法判断人员配置和预算是否由你决定。'],
      near: ['Scheduling assistant', '排班助理'],
      far: ['Recording studio coordinator', '录音棚协调员'],
      bridge: ['A studio coordinator fits performers into a shared room and leaves enough time to reset the equipment between bookings.', '录音棚协调员要为共用一间录音室的演出者安排时段，还得在两场之间留出设备复位时间。'],
      challenge: ['A studio may want an example of moving a session without silently cutting someone else’s time.', '录音棚可能想听一个临时改期的例子，看你怎么避免挤占下一场的时间。'],
      trial: ['Use 20 minutes to book one room from 2 to 4 pm. A singer needs 45 minutes and must leave by 3. A narrator needs 45 minutes and arrives at 3. Allow 15 minutes between bookings. Then move the narrator’s arrival to 3:30 pm.', '用 20 分钟安排一间下午 2 点到 4 点开放的录音室。歌手需录 45 分钟，3 点前要走。旁白演员 3 点到，也需录 45 分钟。两场间隔至少 15 分钟。再把旁白演员的到场时间改成 3 点半。'],
      check: ['A 2 pm start and a 3 pm start both fit. After the change, flag a 15-minute shortfall and ask for a new slot or extended hours.', '分别在 2 点和 3 点开录都能排下。改期后应指出还差 15 分钟，提出另约时段或申请延时。']
    },
    policy: {
      title: ['Designing rules', '设计规则'],
      action: ['I proposed a rule for a recurring decision.', '我针对反复遇到的情况提出了处理规则。'],
      question: ['Where did the rule come from, and what was your part?', '规则是谁想出来的？你参与了哪一部分？'],
      bullet: ['Proposed a rule for handling a recurring decision.', '针对反复出现的情况提出处理规则。'],
      limit: ['A proposal leaves adoption, approval authority and actual effects open.', '提过建议，还不能说明规则被采纳、你有审批权或规则产生了什么效果。'],
      near: ['Operations coordinator', '运营协调员'],
      far: ['Tool library coordinator', '工具借用站协调员'],
      bridge: ['A lending service needs a rule staff can apply when several neighbours request the same item for the same day.', '好几位居民同一天想借同一件工具时，借用站需要一条不同值班员都能执行的规则。'],
      challenge: ['A hiring team may ask who loses out under your rule and when an exception needs approval.', '招聘方可能会问，按这条规则谁会吃亏，哪些例外需要审批？'],
      trial: ['Spend 20 minutes drafting a weekend loan rule for one sewing machine. Give first-time borrowers priority. A has borrowed before. B and C are new and applied at 10 am and noon. Add a tie-breaker, choose a borrower and explain one drawback.', '用 20 分钟给唯一的一台缝纫机拟一条周末外借规则。首次借用者优先。甲借过，乙和丙都是第一次借，分别在上午 10 点和中午申请。补一条同等条件下的取舍办法，选出借用人，写出一个弊端。'],
      check: ['A second reader should get the same choice between B and C. If you choose the earlier request, name who might struggle to apply early.', '另一位值班员照着规则，也应能在乙和丙之间选出同一人。如果先到先得，说明哪些人可能很难早申请。']
    },
    automation: {
      title: ['Automating a step', '自动化处理'],
      action: ['I built a tool to automate a repeated step.', '我做了一个能自动完成重复操作的工具。'],
      question: ['What ran automatically, and which part did you build?', '哪一步会自动执行？其中哪部分是你做的？'],
      bullet: ['Built a tool to automate a repeated step.', '制作工具，自动执行重复操作。'],
      limit: ['This leaves reliability, time saved and use by others unverified.', '还没有证据说明工具是否稳定、节省了多少时间，或是否有人使用。'],
      near: ['Reporting assistant', '报表助理'],
      far: ['Membership operations assistant', '会员运营助理'],
      bridge: ['A membership team can use a simple rule to flag expiring passes before sending reminders. Missing dates need separate treatment.', '会员团队可以用一条简单的规则，在发提醒前筛出即将到期的会员卡。缺少日期时还要单独处理。'],
      challenge: ['The team may ask what your tool does with missing data before trusting it with a real list.', '接手真实名单前，团队可能会先问工具遇到缺失信息时怎么处理。'],
      trial: ['In 20 minutes, write a spreadsheet formula or a set of steps. Flag passes with 0 to 7 days left for reminders, expired passes for renewal and blanks for review. Test 7, 8, 0, −1 and a blank.', '用 20 分钟写一条表格公式或一组处理步骤。剩余 0 到 7 天的标成待提醒，已过期的标成待续期，空白的标成待核实。用 7、8、0、−1 和空白测试。'],
      check: ['Only 7 and 0 get reminders. Leave 8 alone, route −1 to renewal and keep the blank out of both lists. If the blank behaves like zero, check for it first.', '只有 7 和 0 需要提醒。8 暂不处理，−1 进入续期名单，空白单独核实。如果空白被当成 0，先判断是否为空。']
    },
    process: {
      title: ['Following procedures', '按流程操作'],
      action: ['I followed an existing procedure to complete a task.', '我按已有流程完成了任务。'],
      question: ['What steps were already in place, and which did you carry out?', '当时已有怎样的流程？你执行了哪几步？'],
      bullet: ['Carried out work according to an established procedure.', '按照既定流程完成工作。'],
      limit: ['The example leaves open who designed the process or handled exceptions.', '还不清楚谁设计了流程、谁处理例外情况。'],
      near: ['Operations assistant', '运营助理'],
      far: ['Seed bank assistant', '种子库助理'],
      bridge: ['A seed bank follows a set intake procedure to keep each packet linked to its collection site.', '种子库按规定步骤接收每袋种子，确保以后能追溯采集地点。'],
      challenge: ['A seed bank may want evidence that you know when to stop a routine and ask for help.', '种子库可能想了解，遇到哪些情况你会暂停操作并请人核实。'],
      trial: ['Use 20 minutes to make an intake log. Record every packet. File it only if both site and date are present. Hold the rest and note what to request. A says Hill, 2 May. B says Lake. C says 4 May.', '用 20 分钟做一份接收记录。每袋都登记，地点和日期齐全才能入库，其余暂存并注明要补什么。甲标着山坡、5 月 2 日，乙只写了湖边，丙只写了 5 月 4 日。'],
      check: ['Your log should show three packets and only A filed. Request B’s date and C’s site. Revisit any entry you filled from another packet.', '记录里应有三袋，只有甲入库。乙需补日期，丙需补地点。若借用了其他袋的信息，撤掉并标为待补。']
    },
    troubleshooting: {
      title: ['Isolating a fault', '排查故障'],
      action: ['I tested a possible cause of a problem.', '我做了测试来排查问题的可能原因。'],
      question: ['What did you try, and what changed?', '当时你试了什么？结果有什么变化？'],
      bullet: ['Tested a possible cause while investigating a problem.', '排查问题时测试可能的原因。'],
      limit: ['Testing a cause leaves the final diagnosis and any repair unproven.', '做过测试，还不能证明已找到根本原因或完成修复。'],
      near: ['Technical support assistant', '技术支持助理'],
      far: ['Event audio technician', '活动音响技术员'],
      bridge: ['During a sound check, the crew may need to isolate a crackle by changing one part of the audio setup at a time.', '活动试音时，音响团队可能要逐一更换设备，排查杂音来自哪里。'],
      challenge: ['A crew may expect hands-on mixing experience. A written test can only show how you reason through a fault.', '现场团队可能要求实际调音经验。纸上练习只能展示排查思路。'],
      trial: ['Take 20 minutes to write a test log. Mic A crackles on cable X. Mic B is clear on X. A also crackles on Y. Everything else stays fixed. Name a suspect, a next test and a result that would change your mind.', '用 20 分钟写一份测试记录。话筒 A 接线缆 X 有杂音，B 接 X 正常，A 换到 Y 仍有杂音，其他条件不变。写下怀疑对象、下一步测试和会让你改判的结果。'],
      check: ['A is a reasonable suspect. Try B on Y. If B also crackles there, investigate Y as well and keep the diagnosis open.', '可以先怀疑 A。再试 B 接 Y。如果也有杂音，Y 也需要排查，先别下定论。']
    },
    summarising: {
      title: ['Summarising information', '提炼要点'],
      action: ['I condensed longer material into a short summary.', '我把较长的材料整理成了简短摘要。'],
      question: ['What did you keep or leave out of the original?', '原始材料里你保留了什么，又略去了什么？'],
      bullet: ['Condensed source material into a brief summary.', '提炼原始材料的要点，编写简短摘要。'],
      limit: ['A summary alone says little about independent research or final editorial decisions.', '摘要本身还不足以说明你做过独立调研或负责最终定稿。'],
      near: ['Administrative assistant', '行政助理'],
      far: ['Radio production assistant', '广播节目助理'],
      bridge: ['A presenter needs a short cue that preserves the facts listeners need, especially when plans can still change.', '主持人需要简短的播报提示，既要保留听众需要的信息，又要说清哪些安排还可能变。'],
      challenge: ['A producer may ask you to cut a script again without dropping a key condition.', '制作人可能会要求再压缩一次稿件，同时保留关键条件。'],
      trial: ['In 20 minutes, turn these notes into a two-sentence radio cue, then cut it to one sentence. The Saturday market moves from the square to the hall and opens at 10 am. This is its 12th year. Live music depends on funding.', '用 20 分钟把以下信息写成两句广播提示，再缩成一句。周六集市从广场改到礼堂，上午 10 点开市，今年是第 12 届。经费到位后才会安排现场音乐。'],
      check: ['Read it aloud. Both versions should tell listeners when and where to go. If you mention music, keep it conditional.', '读出两个版本。听众都应能听出何时去、去哪里。如果提到音乐，要说明尚未确定。']
    },
    coordination: {
      title: ['Handing work over', '交接任务'],
      action: ['I passed a request to the person handling the next step.', '我把请求转交给了负责下一步的人。'],
      question: ['Who needed the information next, and what did you pass on?', '接下来谁需要这些信息？你转交了什么？'],
      bullet: ['Forwarded a request to the person responsible for the next step.', '将请求转交给负责后续处理的人员。'],
      limit: ['Passing on a request leaves receipt, follow-up and resolution unconfirmed.', '已经转交，还不能说明对方已收到、跟进或解决了问题。'],
      near: ['Dispatch assistant', '调度助理'],
      far: ['Film production runner', '片场助理'],
      bridge: ['On a film set, requests arrive together. A runner gets each change to the right department before the next scene.', '在片场，几条变更可能同时传来。片场助理要在下一场开拍前把信息分别传给对应部门。'],
      challenge: ['A production team may want to see how you chase a missing reply while other requests keep coming.', '剧组可能想知道，新任务不断进来时，你怎么跟进还没回音的那一项。'],
      trial: ['Spend 20 minutes drafting a handover for scene 8. Wardrobe handles clothes and props handles objects. The coat should be blue and the clock should read noon. Only wardrobe has replied “received”. List the recipients, status and next action.', '用 20 分钟写一份第 8 场戏的交接单。服装组管衣服，道具组管物件。外套要换成蓝色，钟面要指向正午。只有服装组回复了“收到”。列出接收方、状态和下一步。'],
      check: ['The coat is acknowledged. The clock still needs a reply from props. Keep both changes open until someone confirms completion.', '服装组已确认收到外套要求。钟面的要求还得向道具组追问。两项都要等有人确认完成才能结单。']
    },
    research: {
      title: ['Comparing options', '比较方案'],
      action: ['I compared options against a set of requirements.', '我按具体要求比较了不同方案。'],
      question: ['What options did you consider, and what mattered?', '当时有哪些选择？你看重哪些条件？'],
      bullet: ['Compared available options against stated requirements.', '根据明确的要求比较备选方案。'],
      limit: ['A comparison leaves open who made the final choice or negotiated terms.', '还不能确定由谁拍板，或谁负责谈条件。'],
      near: ['Purchasing assistant', '采购助理'],
      far: ['Event venue scout', '活动场地考察员'],
      bridge: ['A venue scout compares sites against the organiser’s constraints and spots missing details before anyone puts down a deposit.', '场地考察员要根据主办方的要求比较场地，赶在付订金前找出还需确认的信息。'],
      challenge: ['An organiser may ask for direct confirmation of access arrangements before accepting your recommendation.', '主办方可能要你向场地方直接核实无障碍通行条件，才会接受推荐。'],
      trial: ['Use 20 minutes to compare three halls. You need at least 60 seats, step-free entry and a price up to £500. Oak has 70 seats, steps only and costs £390. Elm has 60, step-free entry and costs £500. Ash has 80 and costs £450, with access unknown. Recommend a hall and write one follow-up question.', '用 20 分钟比较三个场地。要求至少有 60 个座位，能不走台阶进场，费用不超过 500 英镑。甲有 70 座，只有楼梯，收费 390。乙有 60 座，入口平坦，收费 500。丙有 80 座，收费 450，入口情况未知。推荐一个场地，再写一个待核实的问题。'],
      check: ['Elm meets all three conditions. Oak fails on access. Ask Ash about step-free entry before treating the lower price as a saving.', '乙满足全部条件。甲的入口不合要求。先问丙能否全程不走台阶进场，再考虑是否能省钱。']
    },
    support: {
      title: ['Answering enquiries', '解答咨询'],
      action: ['I answered someone’s question about what to do next.', '我回答了对方关于下一步怎么办的问题。'],
      question: ['What did the person ask, and how did you reply?', '对方问了什么？你怎么答复的？'],
      bullet: ['Responded to an enquiry by explaining the next step.', '回复咨询，说明下一步的办理方式。'],
      limit: ['A reply leaves open whether the request was approved or the problem was resolved.', '回复过咨询，还不能说明申请获批或问题已经解决。'],
      near: ['Customer service assistant', '客服助理'],
      far: ['Audience access assistant', '观众无障碍服务助理'],
      bridge: ['A concertgoer may need clear instructions for requesting a captioning device before travelling to the venue.', '观众出发去音乐厅前，可能需要有人讲清楚怎样申请字幕设备。'],
      challenge: ['A venue may ask how you give a useful answer without promising equipment that another team allocates.', '场馆可能会问，设备由别的团队分配时，怎样既给出有用答复，又避免承诺一定有货？'],
      trial: ['Take 20 minutes to reply to “Can I get a captioning device for Friday?” The access desk takes requests by Thursday noon, needs the show time and confirms availability separately. There are two Friday shows. Write a three-line reply.', '用 20 分钟写三行答复。观众问“周五能借到字幕设备吗？”无障碍服务台在周四中午前接受申请，需要知道演出场次，之后另行确认库存。周五有两场演出。'],
      check: ['Ask which show, give the desk and deadline, and leave availability open. If the reply sounds like a reservation, reword it.', '问清场次，说明向哪里申请、何时截止，并保留待确认的状态。如果读起来像已预订成功，就改写。']
    }
  }

  function routes(lang) {
    const index = lang === 'zh' ? 1 : 0
    return Object.entries(families).map(([id, fields]) => {
      const row = { id }
      for (const [key, translations] of Object.entries(fields)) row[key] = translations[index]
      return row
    })
  }

  // Prefer evidence of an action over isolated nouns or titles. Look in both
  // languages on every call so a language switch never changes the suggestions.
  const signals = {
    urgency: [
      /\b(?:put|took|served|handled|dealt with|restocked|sent|returned|did|tackled)\b.{1,40}\bfirst\b.{0,30}\b(?:urgent|waiting|deadline|due|nearly out|running low)\b/,
      /优先(?:把|处理|送|补|发|做|安排|交给|办|接待|拿|挑|选|上架|完成|分配)|(?:先看|看看|先挑|找出|分清).{0,14}(?:最急|更急|比较急|急不急)/,
      /\b(?:prioriti[sz](?:ed?|ing)|triag(?:ed?|ing))\s+(?:the\s+)?(?:\w+ ){0,3}(?:work|requests?|jobs?|tickets?|tasks?|cases?|repairs?|orders?|calls?|issues?|complaints?|incidents?|queries|emails?|messages?)\b/,
      /\b(?:sort(?:ed)?|rank(?:ed)?|order(?:ed)?|cho(?:ose|se)|decid(?:e|ed)|reorder(?:ed)?)\b.{0,55}\b(?:urgency|urgent|time.sensitive|priority|priorities|went first|handle first|do first)\b/,
      /\b(?:put|moved?|sent)\b.{0,30}\burgent\b.{0,40}\b(?:first|ahead|front|top)\b|\burgent\b.{0,40}\b(?:put|moved?)\b.{0,25}\b(?:front|top|first)\b/,
      /(?:按|根据|依据|依照|考虑).{0,14}(?:轻重缓急|紧急|优先级|缓急).{0,20}(?:排|调整|先|决定|处理|分级|分流)|(?:决定|挑出|筛出|判断|优先处理|调整|区分).{0,14}(?:先处理|先做|先修|哪件事先|紧急|优先级|轻重缓急|处理顺序)|(?:安排|排了?|确定).{0,12}优先级|把.{0,10}(?:急件|急单|紧急).{0,12}(?:放在前|排在前|提前|移到前)/
    ],
    checking: [
      /(?:把|将|拿|用).{1,35}(?:和|跟|与|同|对着).{1,25}(?:核对|对照|比对|对了?一遍|对了?一下|对了?对)|(?:逐一|逐项|一一|逐个)(?:核对|比对|对照)/,
      /\b(?:check(?:ed|ing)?|cross.check(?:ed|ing)?|match(?:ed|ing)?|verif(?:y|ied)|compar(?:e|ed))\b.{1,55}\b(?:against|with|for (?:mistakes|errors|discrepancies|mismatches|accuracy|inconsistencies))\b/,
      /\b(?:reconcil(?:e|ed|ing)|cross.check(?:ed|ing)?)\s+\w|\b(?:checked|verified)\b.{0,24}\b(?:labels?|records?|stock counts?|invoices?|entries|receipts?|serial numbers?|figures|totals|data)\b/,
      /(?:负责|做了?)(?:库存|资料|记录|现金|发票|票据|价格|订单|信息|数据)核对|(?:核对|比对|校对|核验|复核|查对|对照|对账)(?!员|岗|专员|主管)(?:了|过|着|数据|账|清单|资料|标签|库存|货架|物品|名单|数量|信息|编号|发票|表格|记录|订单|出入库|合同|原件|收据|价格|产品|条码|箱|单据|商品|实物|打印)|(?:检查|查看).{1,20}(?:有无差错|是否一致|是否相符|有没有错|错漏|是否匹配)/
    ],
    teaching: [
      /\b(?:taught|teach|trained|train|coached|coach|instructed|instruct|mentored|mentor)\s+(?:\w+[ -]){0,3}(?:volunteers?|learners?|staff|team|starters?|hires?|employees?|students?|interns?|colleagues?|classmates?|coworkers?|people|kids|children|adults?|workers?|members?|someone|others?|them|recruits?|trainees?|customers?|newcomers?)\b/,
      /\b(?:show(?:ed|ing)?|walk(?:ed|ing)?|taught|teach|demonstrat(?:ed?|ing)|explained)\b.{1,35}\b(?:how to|how they|through|how i)\b|\bdemonstrat(?:ed?|ing)\b.{0,40}\b(?:task|steps?|procedure|technique|process|operation|to \w+)\b/,
      /(?:示范|演示)(?:了|过|如何|怎样|操作|步骤|给|使用|怎么|这|机器|任务|一遍)|(?:教会?|指导|带教|培训)(?:了|过)?(?:新|志愿者|实习生|同事|员工|学员|小朋友|学生|顾客|家长|他们|大家|别人|团队|组员|伙伴|队友)|手把手教|带新人.{0,8}(?:操作|练习|学习|做)/
    ],
    scheduling: [
      /\b(?:schedule[d]?|reschedule[d]?|book(?:ed)?|arrang(?:ed?|ing)|coordinat(?:ed?|ing)|plan(?:ned)?|assign(?:ed)?|organis(?:ed?|ing)|organiz(?:ed?|ing))\b.{0,40}\b(?:schedules?|shifts?|sessions?|training|meetings?|appointments?|slots?|classes|workshops?|rotas?|rosters?|interviews?|rooms?|visits?|bookings?|times?|calendar)\b/,
      /\b(?:made|created|built|drew up|managed|prepared|set up)\b.{0,35}\b(?:rota|roster|schedule|timetable|calendar)\b/,
      /(?:安排|协调|调整|改约|预订|排定|制定|编制|分配|预约|排了?).{0,15}(?:时段|时间|日程|轮班|班次|培训|班表|课程|会议|场地|教室|面试|预约|档期|值班)|(?:^我|负责|给[^教示演]{1,10}|每周|每天|帮[^教示演]{1,10})(?:排班|排课|排了班|排了课)|排班(?:了|表的编排|表的制定)|(?:给|为)[^教示演]{1,10}安排班/
    ],
    policy: [
      /\b(?:wrote|write|draft(?:ed)?|set|made|created?|develop(?:ed)?|designed?|propos(?:ed?|ing)|defined?|introduce[d]?|establish(?:ed)?|decided)\b.{0,45}\b(?:rules?|policy|policies|guidelines?|criteria|standards?|thresholds?|eligibility|cutoffs?)\b/,
      /(?:制定|制订|拟定|起草|设定|提出|决定|设计|定了|编写|建立|规定).{0,20}(?:规则|制度|政策|准则|标准|条件|门槛|规定|优先级划分|谁可以|哪些人可以)/
    ],
    automation: [
      /\b(?:built|build|wrote|write|made|created?|coded?|develop(?:ed)?|set up|programmed|implemented|designed?)\b.{0,45}\b(?:macros?|automation|automated|automati(?:c|cally)|automate|bots?|formulas?|(?:python|shell|sql|vba|excel) scripts?)\b/,
      /\b(?:wrote|write|built|created|ran my own)\b.{0,25}\bscripts?\b.{0,20}\b(?:to|that|for)\b|\bautomated\s+(?!process engineer|test engineer)\w+/,
      /(?:编写|写了?|搭建|搭了|开发|建了|做了?|创建|制作|配置|设置|设计|实现).{0,22}(?:脚本|宏|公式|自动化|机器人|自动(?:生成|处理|完成|执行|发送|汇总|统计|同步|填))|(?:把|将).{1,20}自动化/
    ],
    process: [
      /\b(?:follow(?:ed|ing)?|applied|used|work(?:ed)? (?:from|through|to)|carried out|stuck to|went through|adhered to|executed)\b.{0,45}\b(?:procedures?|checklists?|instructions?|polic(?:y|ies)|protocols?|steps?|guidelines?|process(?:es)?|sops?|rules?|scripts?|manuals?|playbooks?)\b/,
      /\b(?:ran|run|used|executed)\b.{0,28}\b(?:scripts?|macros?|automations?|automated tools?)\b|\b(?:in|by|according to)\s+(?:the |a )?(?:given|assigned|established|preset|pre.set|fixed|prescribed)\s+order\b/,
      /(?:按|依照|遵循|照着|遵守|执行|落实).{0,16}(?:流程|步骤|操作规程|规定|制度|规则|现成|政策|标准作业|指引|说明|手册|清单|sop|话术|脚本|给的顺序|排好的顺序)|(?:运行|使用|执行|用|跑).{0,12}(?:脚本|宏|自动化工具)/
    ],
    troubleshooting: [
      /\b(?:troubleshot|troubleshoot|diagnos(?:ed?|ing)|debug(?:ged|ging)?|isolat(?:ed?|ing))\s+\w|\b(?:test(?:ed)?|investigat(?:ed?|ing)|check(?:ed)?|traced|looked into|worked out|tracked down)\b.{0,42}\b(?:causes?|hypothesis|faults?|why|source of|suspect(?:ed)?)\b/,
      /(?:排查|定位|诊断|调试|复现|排除|找出|查明|追查|查找)(?:了|过|出|问题|原因|故障|错误|异常|系统|设备|代码|网络|软件|程序|机器|电脑|打印机)|(?:验证|测试|检查).{0,22}(?:原因|导致|故障|假设|为什么)/
    ],
    summarising: [
      /\b(?:summari[sz](?:ed?|ing)|condens(?:ed?|ing)|distill?(?:ed|ing)?|abridged|synopsi[sz]ed)\s+\w|\b(?:wrote|write|prepared|created|produced|drafted|compiled|made|turned)\b.{0,40}\b(?:summar(?:y|ies)|recaps?|briefings?|minutes|digests?)\b/,
      /(?:总结|概括|提炼|归纳|摘录|精简|汇总|梳理)(?:了|过|要点|重点|材料|会议|信息|报告|反馈|访谈|笔记|资料|意见|内容)|(?:整理|写|编写|做|撰写|形成|压缩|浓缩).{0,18}(?:摘要|简报|纪要|要点|重点|小结|概要)/
    ],
    coordination: [
      /\b(?:forward(?:ed|ing)?|rout(?:ed?|ing)|passed?|escalat(?:ed?|ing)|hand(?:ed|ing)? (?:off|over)|sent|relayed|transferred|assigned)\b.{0,45}\b(?:requests?|cases?|issues?|calls?|tickets?|orders?|complaints?|forms?|messages?|queries|reports?|enquiries|inquiries|info(?:rmation)?)\b.{0,22}\b(?:on|over|to)\b/,
      /(?:转交|转发|移交|分派|转给|转达|转接|派给|交接|转派)(?:了|过|给|到|相关|同事|负责人|工单|请求|需求|问题|订单|信息|电话|值班|客户|技术|客服|主管|下一个|负责|维修|当班|下一班|其他|申请|投诉)/
    ],
    research: [
      /\b(?:compar(?:ed?|ing)|assess(?:ed|ing)?|evaluat(?:ed?|ing)|weigh(?:ed|ing)?|review(?:ed|ing)?|rank(?:ed|ing)?)\b.{0,45}\b(?:options?|alternatives?|quotes?|suppliers?|vendors?|venues?|products?|plans?|offers?|bids?|prices?|proposals?|routes?|costs?)\b/,
      /(?:比较|对比|比选|评估|筛选|权衡|比对|考察).{0,18}(?:选项|方案|供应商|报价|场地|产品|价格|备选|路线|平台|服务商|候选|商家|成本)|货比三家/
    ],
    support: [
      /\b(?:answer(?:ed|ing)?|respond(?:ed|ing)? to|repl(?:y|ied|ying) to|handled|addressed)\b.{0,38}\b(?:questions?|enquir(?:y|ies)|inquir(?:y|ies)|quer(?:y|ies))\b|\b(?:explained|told)\b.{0,30}\b(?:next steps?|what to do next|how to apply|how to book)\b/,
      /(?:回答|解答|回复|答复|处理|回应).{0,22}(?:咨询|问题|询问|疑问|提问|问询)|(?:告诉|说明|解释).{0,16}(?:下一步|怎么办|怎么申请|怎么预约|如何办理)/
    ]
  }

  // Work with clauses, keeping the first action in each. Showing someone
  // how to schedule a shift does not imply responsibility for the schedule.
  function firstAction(clause) {
    let best
    for (const [id, rules] of Object.entries(signals)) {
      for (const pattern of rules) {
        const match = pattern.exec(clause)
        if (!match) continue
        if (!best || match.index < best.index ||
            (match.index === best.index && id === 'research' && best.id === 'checking')) {
          best = { id, index: match.index }
        }
      }
    }
    return best
  }

  const correction = /^(?:(?:correction|(?:i )?actually|i meant|i misspoke|i was wrong|to be (?:clear|precise)|that was (?:wrong|incorrect))\b|(?:我)?(?:更正|纠正|说错了|写错了|其实|实际上|准确地?说|应该是|我的意思是))/
  // A short retraction can refer back to the whole account. An explicit
  // denial naming a task below still removes only that task.
  const retraction = /^(?:no|(?:it|that) was(?: not|n't) me|(?:it|that) was someone else|someone else did (?:it|that)|i (?:did not|didn't|never) do (?:it|that)|不对|(?:我)?(?:说反了|记错了|搞错了)|[这那]不是我(?:做的|干的)?|[这那]?是[^我]{1,10}(?:做|干|办|写|排|教)的)$/
  const denial = /\b(?:not|no|never|neither|without|didn'?t|don'?t|doesn'?t|wasn'?t|haven'?t|hasn'?t|couldn'?t|can'?t|cannot|wouldn'?t)\b|没|未曾|从未|并非|不(?:是|曾|负责|会|能|用|需要|参与|涉及|做|管|再)|无权|[未不]$/
  const hypothetical = /\b(?:if|would|could|might|should|wish|want|hope|plan|going|asked|expected|required|supposed|learning|training|hired|assigned|aim|hoping|trying) to\b|\b(?:if|would|could|might|should|will|can|seeking|seeks|watched|observed|witnessed|saw|shadowed|supervised|delegated|asked)\b|如果|希望|想要?|打算|计划|将要|准备|要求我|让我|看着|看过|旁观|观摩|见过|学习|学会|听说|需要|招聘|自动$/
  const indirect = /\b(?:told|instructed|invited|trained|taught|shown|learning|learned) (?:how )?to\b|\b(?:while|when|how|after|before) (?:an?|the|our|my|another) \w+|被要求|被安排|叫我|看见|在旁边看|我(?:让|请|要求)/
  const otherActor = /^(?:an?|the|our|my|another) (?!.*\bi\b)|\b(?:he|she|they|we|you|someone else|team|manager|supervisor|boss|coworker|colleague|system|software|staff|trainer|instructor|department|others?)\b|(?:^|[^给为帮向替跟对])(?:他|她|别人|其他人|同事|主管|经理|店长|组长|领班|班长|老板|老师|导师|师傅|同学|搭档|工程师|团队|大家|系统|软件)(?:们|负责|来|在|帮我|已经|亲自|会|先|也|才|才是|当时|主要|自己)*$/
  const disowned = /\b(?:not me|not by me|by someone else|by my (?:team|manager|supervisor))\b|(?:的|由|是)(?:是|由)?(?:主管|经理|别人|同事|老板|店长|团队|系统|他人|其他人)|不是我|与我无关/
  // Only after a conjunction, a name can switch the subject without a
  // pronoun. Keep "I", unqualified verbs and adverbs like "personally".
  const namedSubject = /^(?:\p{Lu}[\p{L}'-]+(?:\s+\p{Lu}[\p{L}'-]+)?|(?:小(?!心)|老|阿)\p{Script=Han}(?:负责|亲自|来|也)?)$/u
  const retractLast = /^(?:scratch that|(?:我)?(?:撤回|收回)(?:上|前)一句(?:话)?)$/

  function suggest(text, lang) {
    if (typeof text !== 'string' || text.length > 4096) return []
    const input = text.normalize('NFKC').replace(/[‘’]/g, "'")
    if (/<\s*[/!a-z]|&lt;|javascript:|data:text\/html/i.test(input)) return []

    // No original text is retained or returned. Use exact, bounded tokens
    // for the page to look up in the chosen language.
    const clauses = input
      .replace(/(?:https?:\/\/|www\.)\S+|\S+@\S+/gi, ' ')
      .replace(/\b(?:rather than|instead of)\b/gi, ', not ')
      .replace(/\b(?:but|however|instead|and i|then i|i (?:only|just))\b|而是|只是|但是|不过|但我|而我/gi, ', ')
      .replace(/我只(?:是|有)?/g, ', 我')
      .replace(/(?:\bnot only\b|不仅|不但)/gi, ' ')
      .split(/[.,;:。!?、\n]|[—–]|(?:\s-\s)/)
    const result = new Set()
    let lastClaim = null
    let handoff = false
    for (const raw of clauses) {
      // Running a macro written by someone else is still running it. Do
      // not treat a description of its author as a second personal action.
      const original = raw
        .replace(/\b(?:written|created|designed|built|drafted|prepared|set) by\b.*/i, '')
        .replace(/((?:运行|使用|执行|用|跑|按)了?)由(?=.{1,8}(?:写好?|编写|设计|开发|制定)的)/g, '$1')
        .trim()
      if (!original) continue
      const clause = original.toLowerCase()
      // "Our analyst did that" retracts the last claim. Do not remove
      // earlier, unrelated work or interpret a change of shift as a denial.
      if (retractLast.test(clause) ||
          /^(?:(?:the|my|our|another) [a-z-]+|he|she|they) (?:actually )?did (?:it|that)$/.test(clause) ||
          /^(?:that|it) was (?!me$|mine$|correct$|right$|fine$)(?:my |our )?[a-z-]+$/.test(clause) && handoff) {
        result.delete(lastClaim)
        lastClaim = null
        handoff = false
        continue
      }
      handoff = /^(?:wait|hang on|hold on|sorry|one moment)$/.test(clause)
      if (correction.test(clause) || retraction.test(clause)) result.clear()
      if (disowned.test(clause)) {
        const rejected = firstAction(clause)
        if (rejected) result.delete(rejected.id)
        else if (/^(?:not me|不是我)/.test(clause)) result.clear()
        continue
      }
      // A denial also covers a list of actions until a new subject or
      // contrast starts. Repeated matches never increase a suggestion's rank.
      const pieces = original.split(/\b(?:and|then|also)\b|然后|并且|同时|还(?:有|负责)?|并(?!非|没|不|未)/i)
      for (const [i, part] of pieces.entries()) {
        const piece = part.toLowerCase()
        // Connected details can span “and”, as in “urgent and moved to the front”.
        const act = firstAction(piece) || (i === 0 && pieces.length > 1 && firstAction(clause))
        // A name can occupy a whole part when followed by "also".
        if (i > 0 && namedSubject.test(part.slice(0, act ? act.index : undefined).trim())) break
        if (!act || act.index >= piece.length) continue
        const prefix = piece.slice(0, act.index).trim()
        if (denial.test(prefix)) {
          result.delete(act.id)
          break
        }
        if (/\b(?:were|was|been|are|is|being)$/.test(prefix) && /^[a-z-]+ed\b/.test(piece.slice(act.index))) break
        if (hypothetical.test(prefix) || indirect.test(prefix) || otherActor.test(prefix)) break
        if (act.id === 'checking' && /^(?:核对|核验|复核|比对|校对)了?$/.test(piece.slice(act.index)) && !prefix.includes('把')) continue
        lastClaim = act.id
        result.add(act.id)
      }
    }
    return [...result].slice(0, 3)
  }

  const engine = { routes, suggest }
  globalThis.ExploreEngine = engine
  if (typeof module !== 'undefined' && module.exports) module.exports = engine
})()

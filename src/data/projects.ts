import type { BlogProject } from '../lib/ai/types';
import { SITE } from '../lib/site';

interface ProjectFigure {
  src: string;
  width: number;
  height: number;
  alt: string;
  caption: string;
}

interface Project extends BlogProject {
  details: {
    platform: string;
    action?: { label: string; href: string };
    sourceNote?: string;
    layout?: 'portraits' | 'stickers';
    figures: [ProjectFigure, ...ProjectFigure[]];
    story: { title: string; text: string };
    implementation: string;
  };
}

const projects: Project[] = [
  {
    slug: 'smart-cockpit-agent',
    name: 'smart-cockpit-agent',
    title: '多模态智能座舱 Agent',
    description: '在电脑上模拟车内对话。试着调空调、查车况，看看助手何时会停下来等你确认。',
    href: `${SITE.github}/smart-cockpit-agent`,
    stack: ['Python', 'LangGraph', 'MCP', 'Streamlit'],
    status: '进行中',
    details: {
      platform: '本地模拟',
      figures: [
        {
          src: '/images/projects/cockpit.webp', width: 3054, height: 1656,
          alt: '中控屏左侧是仪表，中间是模拟道路，右侧是 NOVA 助手的对话',
          caption: '在右边说「有点热，把空调调到 22 度」，左边仪表上的温度也跟着变成了 22°C。'
        },
        {
          src: '/images/projects/cockpit-1.webp', width: 1280, height: 672,
          alt: '调试界面同时展示驾驶员状态、疲劳提示和打开后备箱的确认选项',
          caption: '换成「打开后备箱」，助手会先给出确认和取消两个选项。左侧还能模拟驾驶员疲劳，观察预警出现的时机。'
        }
      ],
      story: {
        title: '一句话，几种不同的回应',
        text: '「还剩多少电」只要读一个数，「有点热」需要推断乘客的意图，而打开后备箱还得等人点头。把这几句话放在同一块中控屏上，就能对照着看助手做了什么、车里的状态又发生了什么变化。'
      },
      implementation: 'Python 模拟车辆信号和驾驶员状态。接入 Agent 服务后，LangGraph 组织决策步骤，通过 MCP 调用车控和导航工具。遇到故障码一类的问题，助手还可以检索本地车主手册。'
    }
  },
  {
    slug: 'chick-crossing',
    name: 'chick-crossing',
    title: '小鸡过马路',
    description: '跟着小黄鸡等车流露出空隙，一条车道一条车道地走到街对面。',
    href: 'https://github.com/jiasuxie92-jpg/chick-crossing',
    stack: ['Vue 3', 'TypeScript', 'Three.js', 'Vite'],
    status: '进行中',
    details: {
      platform: '浏览器',
      sourceNote: '该仓库暂时无法公开访问。',
      figures: [
        {
          src: '/images/projects/chick-crossing.webp', width: 3056, height: 1656,
          alt: '小黄鸡站在街角的斑马线前，身后是低多边形风格的小镇和车流',
          caption: '从街边出发，沿着斑马线穿过小镇。四个关卡里，马路从四车道逐渐加宽到八车道。'
        },
        {
          src: '/images/projects/chick-play.png', width: 1440, height: 810,
          alt: '第一关的低机位画面，小鸡在斑马线前观察迎面驶来的车',
          caption: '按住左右方向键或 A、D 横向移动，松开就停。手机上用屏幕下方的两个方向按钮。'
        }
      ],
      story: {
        title: '把镜头放到小鸡的高度',
        text: '从高处看，车和车之间的空隙一目了然。视线降到路面，一辆刚开过去的车可能正好挡住下一条车道。走到一半停下来，等视野重新打开，往往比一口气冲过去更稳。'
      },
      implementation: 'Three.js 用简单的几何体搭出小镇、车辆和小鸡。相机只跟着小鸡横移，游戏每秒更新 120 次物理状态，并检查两次更新之间的移动轨迹，减少高速车辆穿过角色却没触发碰撞的情况。'
    }
  },
  {
    slug: 'hbti',
    name: 'HBTI_0427',
    title: 'HBTI 生日人格测试',
    description: '给朋友的生日礼物。把聊天里的表情包和一起看过的电影写成 25 道选择题，答完拆开一份随机惊喜。',
    href: `${SITE.github}/HBTI_0427`,
    stack: ['Next.js', 'TypeScript', 'shadcn/ui'],
    status: '已完成',
    details: {
      platform: '浏览器',
      layout: 'stickers',
      figures: [
        {
          src: '/images/projects/hbti-night.jpeg', width: 140, height: 134,
          alt: '「晚安包」结果插图，一只盖着黄色被子的小猫',
          caption: '「晚安包」是睡前聊天的最后一条消息。'
        },
        {
          src: '/images/projects/hbti-cat.jpeg', width: 132, height: 128,
          alt: '「猫猫头」结果插图，圆眼睛的白猫直视镜头',
          caption: '「猫猫头」把常发的那张表情包变成了人格名。'
        }
      ],
      story: {
        title: '把生日祝福藏进选项里',
        text: '「你最常用的表情包是什么？」光是看到选项，就能想起平时聊天的语气。下一题又可能问起一起看过的电影。等到最后揭晓结果，熟悉的表情包还会再出现一次。'
      },
      implementation: '页面分为开场、答题和揭晓结果三个阶段。答完最后一题，程序会从 10 份结果里随机抽出一份，展示名字、配图和专属寄语。哪怕每次选得一模一样，也有机会拆到不同的祝福。'
    }
  },
  {
    slug: 'sleep-simulator',
    name: 'sleeping_simulator',
    title: '睡觉模拟器',
    description: '一间可以慢慢布置的小卧室。让房间安静下来，醒来时翻开日记，看看昨晚做了什么梦。',
    href: `${SITE.github}/sleep_simulator`,
    stack: ['Vue 3', 'TypeScript', 'Vite'],
    status: '已发布',
    details: {
      platform: '浏览器',
      action: { label: '在线体验', href: 'https://slantedbookshelf.github.io/sleep_simulator/' },
      figures: [
        {
          src: '/images/projects/sleep-room.webp', width: 1360, height: 730,
          alt: '安静卧室里的月亮、床头灯和盖着被子的小人',
          caption: '点一下「开始今晚的睡眠」，把剩下的时间留给窗外的月亮和床头那盏小灯。'
        },
        {
          src: '/images/projects/sleep-diary.webp', width: 1360, height: 1117,
          alt: '醒来后的星空梦境日记，记录了半夜翻身的小插曲和获得的奖励',
          caption: '这次梦见在屋顶数星星，半夜还翻了个身。日记里的时长和评分都是游戏中的模拟结果。'
        }
      ],
      story: {
        title: '醒来以后，读一篇小日记',
        text: '睡着的时候不用一直盯着屏幕。回到卧室，除了梦里的故事，还能收下月露和梦境碎片。攒够月露，就可以给房间升级，换一个地方做梦。'
      },
      implementation: '卧室里的月亮、云朵、床和灯由 Vue 组件和 CSS 组合绘制。入睡和醒来时，房间的光线跟着状态变化，结束时再把梦境、夜里的小插曲和奖励写进同一条记录。'
    }
  },
  {
    slug: 'easy-copy',
    name: 'Easy_copy',
    title: '随记板',
    description: '一个悬浮在 Windows 桌面上的文本暂存板。连续复制几段资料，回到文档里再挑需要的那一句。',
    href: `${SITE.github}/Easy_copy`,
    stack: ['Python', 'PySide6'],
    status: '已发布',
    details: {
      platform: 'Windows',
      action: { label: '下载 Windows 版', href: `${SITE.github}/Easy_copy/releases/latest` },
      layout: 'portraits',
      figures: [
        {
          src: '/images/projects/easy-panel.png', width: 736, height: 832,
          alt: '随记板悬浮窗口，刚复制的内容和历史记录分开显示',
          caption: '新复制的文字排在最上面，之前的几段仍然留在手边。按 Esc 就能收起面板。'
        },
        {
          src: '/images/projects/easy-copy.webp', width: 956, height: 1280,
          alt: '随记板功能海报，展示自动收集、长文折叠和一键复制',
          caption: '长文默认折叠。展开后只选中需要的一句再复制，它就会单独成为一条新记录。'
        }
      ],
      story: {
        title: '刚才复制的那段话还在吗？',
        text: '整理资料时，先复制了原文，再顺手复制网址，回到笔记里往往就只剩下网址了。随记板把每次复制的文字按顺序留下来，等写到引用的地方，再把原文和出处分别取出来。'
      },
      implementation: '用 PySide6 做了一个置顶的小窗口，监听剪贴板里的文本变化。重复复制会把旧条目移到顶部，记录保存在本机的 JSON 文件中。面板底部可以暂停收集，也可以一键清空。'
    }
  },
  {
    slug: 'raining-music',
    name: 'Raining_music',
    title: '雨声音乐',
    description: '可以搜歌、听歌、收藏歌单的网页播放器。想不起歌名的时候，也可以跟雨声助手聊聊今天的心情。',
    href: `${SITE.github}/Raining-Music`,
    stack: ['Vue 3', 'Spring Boot', 'MySQL', 'Spring AI'],
    status: '已发布',
    details: {
      platform: '浏览器',
      figures: [
        {
          src: '/images/projects/music-home.jpg', width: 1360, height: 790,
          alt: '雨声音乐首页，左侧为曲库导航，右侧展示轮播图和推荐歌单',
          caption: '从推荐页挑一张歌单，或按歌曲、歌手和歌单搜索。图中用博客插画搭配示例歌单展示首页布局。'
        },
        {
          src: '/images/projects/music-chat.jpg', width: 817, height: 603,
          alt: '侧边的雨声助手对话框，输入框里写着想听点适合雨天散步的歌',
          caption: '「想听点适合雨天散步的歌。」把场景告诉雨声助手，还可以接着补充偏爱的风格或歌手。'
        }
      ],
      story: {
        title: '从一句心情开始找歌',
        text: '有时候知道自己想听哪一首，有时候只知道今天想听点安静的。搜索框留给前一种情况，后一种就交给播放器旁边的对话窗口。打开助手时，刚才浏览的歌单还在旁边。'
      },
      implementation: 'Vue 负责播放器和曲库管理界面，Spring Boot 提供搜索、收藏和评论接口。雨声助手通过 Spring AI 调用曲库查询工具，按关键词或风格查找歌曲，并保留多轮对话的上下文。'
    }
  },
  {
    slug: 'cozy-pet-puzzle',
    name: 'Cozy_Pet_Puzzle',
    title: '萌宠投喂屋',
    description: '一款借用了 2048 滑动方式的解谜游戏。让猫和狗同时停在各自的餐垫上，就能一起开饭。',
    href: `${SITE.github}/Cozy-Pet-Puzzle`,
    stack: ['TypeScript', 'Three.js', 'Vite'],
    status: '已发布',
    details: {
      platform: '浏览器',
      action: { label: '在线试玩', href: 'https://slantedbookshelf.github.io/Cozy-Pet-Puzzle/' },
      figures: [
        {
          src: '/images/projects/cozy-pet.webp', width: 1280, height: 800,
          alt: '第三关的街角小屋，猫和狗站在花箱下方，两张餐垫在右上角',
          caption: '按一次方向键，猫和狗就一起滑到底。花箱、墙边和同伴都能帮它们停在合适的位置。'
        },
        {
          src: '/images/projects/cozy-first.webp', width: 1440, height: 900,
          alt: '小猫在第一关到达餐垫，两步拿到三星',
          caption: '第一关只要两步。通关时可以对照最少步数，再试一次，看看有没有更短的路线。'
        }
      ],
      story: {
        title: '先到的小猫也会滑走',
        text: '猫已经站在小鱼干面前，狗还差一步。再按一次方向键，猫也会跟着离开。试着让它先靠在花箱旁边，借助障碍物挡住下一步，两位小客人就有机会同时入座。'
      },
      implementation: '游戏先在二维网格里算出每只动物的落点，再用 Three.js 把移动和进食过程演出来。关卡设计时用广度优先搜索找出最短路径，给通关后的步数比较提供依据。'
    }
  }
];

export const vibeWorks = projects.map(project => {
  const { src, alt, width, height } = project.details.figures[0];
  return { ...project, preview: { src, alt, width, height } };
});

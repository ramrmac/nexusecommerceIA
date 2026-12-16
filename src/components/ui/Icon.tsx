// Nexus Affiliate Commerce AI - Icono unificado
// Renderiza iconos con lucide-react (dependencia local, sin red).
// Los nombres siguen la convención de Material Symbols usada en los datos y
// en la navegación; se traducen al componente de lucide más parecido.
// Cualquier nombre sin mapeo renderiza `MoreHorizontal` en lugar de texto plano,
// para que nunca aparezca el nombre del icono como contenido visible.
import * as Lucide from 'lucide-react';
import type { SVGProps } from 'react';

const ICONS: Record<string, typeof Lucide.MoreHorizontal> = {
  dashboard: Lucide.LayoutDashboard,
  logout: Lucide.LogOut,
  timeline: Lucide.Timeline,
  notifications: Lucide.Bell,
  insights: Lucide.BarChart3,
  search: Lucide.Search,
  business_center: Lucide.Building2,
  trending_up: Lucide.TrendingUp,
  'trending-up': Lucide.TrendingUp,
  trending_down: Lucide.TrendingDown,
  shopping_cart: Lucide.ShoppingCart,
  'shopping-cart': Lucide.ShoppingCart,
  shopping_cart_checkout: Lucide.ShoppingCart,
  inventory: Lucide.Package,
  hub: Lucide.Share2,
  assessment: Lucide.CheckCircle,
  campaign: Lucide.Mail,
  construction: Lucide.HardHat,
  web: Lucide.Globe,
  globe: Lucide.Globe,
  funnel_chart: Lucide.PieChart,
  smart_toy: Lucide.Bot,
  bolt: Lucide.Zap,
  automation: Lucide.Settings,
  schedule: Lucide.Calendar,
  chat: Lucide.MessageCircle,
  'message-circle': Lucide.MessageCircle,
  android: Lucide.Smartphone,
  phone_android: Lucide.Smartphone,
  phone: Lucide.Smartphone,
  'user-plus': Lucide.UserPlus,
  people: Lucide.Users,
  users: Lucide.Users,
  account_balance: Lucide.Banknote,
  bank: Lucide.Banknote,
  receipt: Lucide.Receipt,
  webhook: Lucide.Link2,
  sync: Lucide.RefreshCw,
  analytics: Lucide.BarChart3,
  'bar-chart-3': Lucide.BarChart3,
  check_circle: Lucide.CheckCircle,
  show_chart: Lucide.LineChart,
  description: Lucide.FileText,
  history: Lucide.History,
  settings: Lucide.Settings,
  close: Lucide.X,
  menu: Lucide.Menu,
  expand_more: Lucide.ChevronDown,
  expand_less: Lucide.ChevronUp,
  chevron_left: Lucide.ChevronLeft,
  chevron_right: Lucide.ChevronRight,
  add: Lucide.Plus,
  download: Lucide.Download,
  refresh: Lucide.RefreshCw,
  auto_awesome: Lucide.Sparkles,
  warning_amber: Lucide.AlertTriangle,
  info_outline: Lucide.Info,
  error_outline: Lucide.CircleAlert,
  person: Lucide.User,
  groups: Lucide.Users,
  group: Lucide.Users,
  brain: Lucide.Brain,
  integration_instructions: Lucide.Link2,
  arrow_forward: Lucide.ArrowRight,
  person_add: Lucide.UserPlus,
  inbox: Lucide.Inbox,
  arrow_upward: Lucide.ChevronUp,
  arrow_downward: Lucide.ChevronDown,
  unfold_more: Lucide.ChevronDown,
  attach_money: Lucide.CreditCard,
  neutral: Lucide.Minus,
};

export interface IconProps extends SVGProps<SVGSVGElement> {
  name: string;
  size?: number | string;
}

export function Icon({ name, size = 20, ...props }: IconProps) {
  const Component = ICONS[name] ?? Lucide.MoreHorizontal;
  return <Component size={size} {...props} />;
}

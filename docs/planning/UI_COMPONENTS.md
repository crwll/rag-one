# UI Компоненты (Shadcn/ui)

## 📦 Установка компонентов

### Все необходимые компоненты одной командой:

```bash
# Базовые компоненты
npx shadcn@latest add button input textarea select checkbox radio-group switch label

# Отображение данных
npx shadcn@latest add card table badge avatar separator

# Навигация
npx shadcn@latest add tabs dropdown-menu menubar breadcrumb

# Модальные окна и уведомления
npx shadcn@latest add dialog alert-dialog toast alert

# Feedback
npx shadcn@latest add skeleton progress

# Аналитика
npx shadcn@latest add chart

# Дополнительно
npx shadcn@latest add accordion collapsible tooltip popover scroll-area command calendar
```

---

## 🎨 Компоненты по категориям

### 1. Формы и ввод

#### Button
```tsx
import { Button } from "@/components/ui/button"

<Button variant="default">Сохранить</Button>
<Button variant="destructive">Удалить</Button>
<Button variant="outline">Отмена</Button>
<Button variant="ghost">Подробнее</Button>
<Button variant="link">Ссылка</Button>

// С иконкой
<Button>
  <PlusIcon className="mr-2 h-4 w-4" />
  Создать
</Button>
```

#### Input
```tsx
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"

<div className="space-y-2">
  <Label htmlFor="email">Email</Label>
  <Input
    id="email"
    type="email"
    placeholder="email@example.com"
  />
</div>
```

#### Textarea
```tsx
import { Textarea } from "@/components/ui/textarea"

<Textarea
  placeholder="Введите системный промпт..."
  rows={10}
/>
```

#### Select
```tsx
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"

<Select>
  <SelectTrigger>
    <SelectValue placeholder="Выберите бота" />
  </SelectTrigger>
  <SelectContent>
    <SelectItem value="bot1">Bot 1</SelectItem>
    <SelectItem value="bot2">Bot 2</SelectItem>
  </SelectContent>
</Select>
```

#### Checkbox
```tsx
import { Checkbox } from "@/components/ui/checkbox"

<div className="flex items-center space-x-2">
  <Checkbox id="terms" />
  <label htmlFor="terms">Принимаю условия</label>
</div>
```

#### Switch
```tsx
import { Switch } from "@/components/ui/switch"
import { Label } from "@/components/ui/label"

<div className="flex items-center space-x-2">
  <Switch id="active" />
  <Label htmlFor="active">Активен</Label>
</div>
```

---

### 2. Отображение данных

#### Card
```tsx
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

<Card>
  <CardHeader>
    <CardTitle>Бот "Элегант"</CardTitle>
    <CardDescription>Салон красоты</CardDescription>
  </CardHeader>
  <CardContent>
    <p>Активных запросов: 142</p>
  </CardContent>
</Card>
```

#### Table
```tsx
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"

<Table>
  <TableHeader>
    <TableRow>
      <TableHead>Название</TableHead>
      <TableHead>Статус</TableHead>
      <TableHead className="text-right">Действия</TableHead>
    </TableRow>
  </TableHeader>
  <TableBody>
    <TableRow>
      <TableCell>Документ 1</TableCell>
      <TableCell>
        <Badge variant="success">Synced</Badge>
      </TableCell>
      <TableCell className="text-right">
        <Button variant="ghost" size="sm">Редактировать</Button>
      </TableCell>
    </TableRow>
  </TableBody>
</Table>
```

#### Badge
```tsx
import { Badge } from "@/components/ui/badge"

<Badge variant="default">Active</Badge>
<Badge variant="secondary">Inactive</Badge>
<Badge variant="destructive">Error</Badge>
<Badge variant="outline">Draft</Badge>
```

---

### 3. Навигация

#### Tabs
```tsx
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"

<Tabs defaultValue="account">
  <TabsList>
    <TabsTrigger value="account">Аккаунт</TabsTrigger>
    <TabsTrigger value="password">Пароль</TabsTrigger>
  </TabsList>
  <TabsContent value="account">
    Настройки аккаунта
  </TabsContent>
  <TabsContent value="password">
    Смена пароля
  </TabsContent>
</Tabs>
```

#### Dropdown Menu
```tsx
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu"

<DropdownMenu>
  <DropdownMenuTrigger asChild>
    <Button variant="ghost">
      <MoreHorizontal className="h-4 w-4" />
    </Button>
  </DropdownMenuTrigger>
  <DropdownMenuContent align="end">
    <DropdownMenuItem>Редактировать</DropdownMenuItem>
    <DropdownMenuItem>Синхронизировать</DropdownMenuItem>
    <DropdownMenuItem className="text-red-600">Удалить</DropdownMenuItem>
  </DropdownMenuContent>
</DropdownMenu>
```

---

### 4. Модальные окна

#### Dialog
```tsx
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog"

<Dialog>
  <DialogTrigger asChild>
    <Button>Создать бота</Button>
  </DialogTrigger>
  <DialogContent>
    <DialogHeader>
      <DialogTitle>Новый бот</DialogTitle>
      <DialogDescription>
        Создайте нового Telegram бота
      </DialogDescription>
    </DialogHeader>
    {/* Форма */}
  </DialogContent>
</Dialog>
```

#### Alert Dialog (для подтверждения)
```tsx
import { AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter, AlertDialogHeader, AlertDialogTitle, AlertDialogTrigger } from "@/components/ui/alert-dialog"

<AlertDialog>
  <AlertDialogTrigger asChild>
    <Button variant="destructive">Удалить</Button>
  </AlertDialogTrigger>
  <AlertDialogContent>
    <AlertDialogHeader>
      <AlertDialogTitle>Вы уверены?</AlertDialogTitle>
      <AlertDialogDescription>
        Это действие нельзя отменить. Документ будет удалён навсегда.
      </AlertDialogDescription>
    </AlertDialogHeader>
    <AlertDialogFooter>
      <AlertDialogCancel>Отмена</AlertDialogCancel>
      <AlertDialogAction onClick={handleDelete}>Удалить</AlertDialogAction>
    </AlertDialogFooter>
  </AlertDialogContent>
</AlertDialog>
```

#### Toast (уведомления)
```tsx
import { useToast } from "@/components/ui/use-toast"
import { Toaster } from "@/components/ui/toaster"

function MyComponent() {
  const { toast } = useToast()

  const handleSave = () => {
    // ... сохранение
    toast({
      title: "Успешно сохранено",
      description: "Документ был синхронизирован с Qdrant",
    })
  }

  return (
    <>
      <Button onClick={handleSave}>Сохранить</Button>
      <Toaster />
    </>
  )
}

// Варианты toast
toast({
  title: "Успех",
  description: "Операция выполнена",
  variant: "default",
})

toast({
  title: "Ошибка",
  description: "Не удалось сохранить",
  variant: "destructive",
})
```

---

### 5. Feedback

#### Skeleton (загрузка)
```tsx
import { Skeleton } from "@/components/ui/skeleton"

// Для карточки
<Card>
  <CardHeader>
    <Skeleton className="h-4 w-[250px]" />
    <Skeleton className="h-4 w-[200px]" />
  </CardHeader>
  <CardContent>
    <Skeleton className="h-32 w-full" />
  </CardContent>
</Card>

// Для таблицы
<TableBody>
  {[1, 2, 3].map((i) => (
    <TableRow key={i}>
      <TableCell><Skeleton className="h-4 w-[200px]" /></TableCell>
      <TableCell><Skeleton className="h-4 w-[100px]" /></TableCell>
    </TableRow>
  ))}
</TableBody>
```

#### Alert
```tsx
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { AlertCircle } from "lucide-react"

<Alert>
  <AlertCircle className="h-4 w-4" />
  <AlertTitle>Внимание</AlertTitle>
  <AlertDescription>
    Документы не синхронизированы с Qdrant
  </AlertDescription>
</Alert>

// Варианты
<Alert variant="default">...</Alert>
<Alert variant="destructive">...</Alert>
```

#### Progress
```tsx
import { Progress } from "@/components/ui/progress"

<Progress value={66} />
```

---

### 6. Аналитика

#### Chart (с recharts)
```tsx
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

const data = [
  { date: '2024-12-01', queries: 45 },
  { date: '2024-12-02', queries: 52 },
  { date: '2024-12-03', queries: 61 },
]

<Card>
  <CardHeader>
    <CardTitle>Запросы по дням</CardTitle>
    <CardDescription>Последние 7 дней</CardDescription>
  </CardHeader>
  <CardContent>
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="date" />
        <YAxis />
        <Tooltip />
        <Line type="monotone" dataKey="queries" stroke="#8884d8" strokeWidth={2} />
      </LineChart>
    </ResponsiveContainer>
  </CardContent>
</Card>
```

---

## 🏗 Примеры композиции компонентов

### Пример 1: Форма создания бота

```tsx
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Switch } from "@/components/ui/switch"
import { Label } from "@/components/ui/label"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

export function BotForm() {
  return (
    <Card className="w-full max-w-2xl">
      <CardHeader>
        <CardTitle>Создать нового бота</CardTitle>
        <CardDescription>Настройте Telegram RAG бота</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="space-y-2">
          <Label htmlFor="name">Название бота</Label>
          <Input id="name" placeholder="Мой RAG бот" />
        </div>

        <div className="space-y-2">
          <Label htmlFor="token">Telegram токен</Label>
          <Input id="token" type="password" placeholder="123456:ABC-DEF..." />
        </div>

        <div className="space-y-2">
          <Label htmlFor="description">Описание</Label>
          <Textarea id="description" placeholder="Описание бота..." />
        </div>

        <div className="space-y-2">
          <Label htmlFor="collection">Коллекция</Label>
          <Select>
            <SelectTrigger>
              <SelectValue placeholder="Выберите коллекцию" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="col1">Beauty Salon Knowledge</SelectItem>
              <SelectItem value="col2">Restaurant Menu</SelectItem>
            </SelectContent>
          </Select>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div className="space-y-2">
            <Label htmlFor="model">Модель LLM</Label>
            <Select defaultValue="gpt-4o-mini">
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="gpt-4o-mini">GPT-4o Mini</SelectItem>
                <SelectItem value="gpt-4o">GPT-4o</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="space-y-2">
            <Label htmlFor="temperature">Temperature</Label>
            <Input id="temperature" type="number" defaultValue="0.7" step="0.1" />
          </div>
        </div>

        <div className="flex items-center space-x-2">
          <Switch id="active" defaultChecked />
          <Label htmlFor="active">Активен</Label>
        </div>

        <div className="flex gap-2 pt-4">
          <Button type="submit" className="flex-1">Создать бота</Button>
          <Button type="button" variant="outline">Отмена</Button>
        </div>
      </CardContent>
    </Card>
  )
}
```

---

### Пример 2: Таблица документов с действиями

```tsx
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu"
import { MoreHorizontal, Edit, Trash2, RefreshCw } from "lucide-react"
import { Checkbox } from "@/components/ui/checkbox"

export function DocumentTable({ documents, onEdit, onDelete, onSync }) {
  return (
    <div className="rounded-md border">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead className="w-12">
              <Checkbox />
            </TableHead>
            <TableHead>Заголовок</TableHead>
            <TableHead>Категория</TableHead>
            <TableHead>Теги</TableHead>
            <TableHead>Статус</TableHead>
            <TableHead>Использований</TableHead>
            <TableHead className="text-right">Действия</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {documents.map((doc) => (
            <TableRow key={doc.id}>
              <TableCell>
                <Checkbox />
              </TableCell>
              <TableCell className="font-medium">{doc.title}</TableCell>
              <TableCell>
                <Badge variant="secondary">{doc.category}</Badge>
              </TableCell>
              <TableCell>
                <div className="flex gap-1 flex-wrap">
                  {doc.tags.map((tag) => (
                    <Badge key={tag} variant="outline" className="text-xs">
                      {tag}
                    </Badge>
                  ))}
                </div>
              </TableCell>
              <TableCell>
                <Badge variant={doc.is_synced ? "default" : "destructive"}>
                  {doc.is_synced ? "Synced" : "Not Synced"}
                </Badge>
              </TableCell>
              <TableCell>{doc.usage_count}</TableCell>
              <TableCell className="text-right">
                <DropdownMenu>
                  <DropdownMenuTrigger asChild>
                    <Button variant="ghost" size="sm">
                      <MoreHorizontal className="h-4 w-4" />
                    </Button>
                  </DropdownMenuTrigger>
                  <DropdownMenuContent align="end">
                    <DropdownMenuItem onClick={() => onEdit(doc)}>
                      <Edit className="mr-2 h-4 w-4" />
                      Редактировать
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => onSync(doc)}>
                      <RefreshCw className="mr-2 h-4 w-4" />
                      Синхронизировать
                    </DropdownMenuItem>
                    <DropdownMenuItem
                      onClick={() => onDelete(doc)}
                      className="text-red-600"
                    >
                      <Trash2 className="mr-2 h-4 w-4" />
                      Удалить
                    </DropdownMenuItem>
                  </DropdownMenuContent>
                </DropdownMenu>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  )
}
```

---

### Пример 3: Dashboard с графиками

```tsx
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { Badge } from "@/components/ui/badge"
import { ArrowUpIcon, ArrowDownIcon } from "lucide-react"

export function DashboardPage() {
  const stats = [
    { title: "Всего запросов", value: "1,234", change: "+12%", trend: "up" },
    { title: "Среднее время ответа", value: "245ms", change: "-8%", trend: "down" },
    { title: "Успешных ответов", value: "98.5%", change: "+2%", trend: "up" },
    { title: "Активных ботов", value: "3", change: "0%", trend: "neutral" },
  ]

  const chartData = [
    { date: '1 Дек', queries: 45 },
    { date: '2 Дек', queries: 52 },
    { date: '3 Дек', queries: 48 },
    { date: '4 Дек', queries: 61 },
    { date: '5 Дек', queries: 55 },
  ]

  return (
    <div className="space-y-4">
      {/* Статистические карточки */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => (
          <Card key={stat.title}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">
                {stat.title}
              </CardTitle>
              {stat.trend === "up" && <ArrowUpIcon className="h-4 w-4 text-green-500" />}
              {stat.trend === "down" && <ArrowDownIcon className="h-4 w-4 text-green-500" />}
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stat.value}</div>
              <p className="text-xs text-muted-foreground">
                {stat.change} от прошлой недели
              </p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* График запросов */}
      <Card>
        <CardHeader>
          <CardTitle>Запросы пользователей</CardTitle>
          <CardDescription>Последние 5 дней</CardDescription>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Line
                type="monotone"
                dataKey="queries"
                stroke="hsl(var(--primary))"
                strokeWidth={2}
              />
            </LineChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>
    </div>
  )
}
```

---

## 🎯 Best Practices

### 1. Используйте варианты компонентов

```tsx
// Правильно - используйте семантические варианты
<Button variant="destructive">Удалить</Button>
<Badge variant="outline">Draft</Badge>

// Неправильно - кастомные стили
<Button className="bg-red-500">Удалить</Button>
```

### 2. Accessibility (доступность)

```tsx
// Используйте Label для input
<Label htmlFor="email">Email</Label>
<Input id="email" type="email" />

// Используйте aria-label для icon buttons
<Button variant="ghost" aria-label="Редактировать">
  <Edit className="h-4 w-4" />
</Button>
```

### 3. Responsive design

```tsx
// Используйте Tailwind responsive classes
<div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
  {/* Карточки */}
</div>
```

### 4. Loading states

```tsx
// Используйте Skeleton для loading
{isLoading ? (
  <Skeleton className="h-32 w-full" />
) : (
  <Card>...</Card>
)}
```

### 5. Confirm actions

```tsx
// Всегда подтверждайте деструктивные действия
<AlertDialog>
  <AlertDialogTrigger asChild>
    <Button variant="destructive">Удалить</Button>
  </AlertDialogTrigger>
  <AlertDialogContent>
    <AlertDialogTitle>Вы уверены?</AlertDialogTitle>
    {/* ... */}
  </AlertDialogContent>
</AlertDialog>
```

---

## 📚 Полезные ресурсы

- **Shadcn/ui документация**: https://ui.shadcn.com/
- **Radix UI**: https://www.radix-ui.com/
- **Tailwind CSS**: https://tailwindcss.com/
- **Lucide Icons**: https://lucide.dev/
- **Recharts**: https://recharts.org/

---

**Дата создания**: 2024-12-15
**Версия**: 1.0

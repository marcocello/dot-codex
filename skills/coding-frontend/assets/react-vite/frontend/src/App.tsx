import { useState, type FormEvent } from 'react'
import { Button } from '@/components/ui/button'

type Item = { id: number; name: string; packed: boolean }

export function App() {
  const [name, setName] = useState('')
  const [items, setItems] = useState<Item[]>([{ id: 1, name: 'Water bottle', packed: false }])
  const packed = items.filter((item) => item.packed).length

  function addItem(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const label = name.trim()
    if (!label) return
    setItems((current) => [...current, { id: current.length + 1, name: label, packed: false }])
    setName('')
  }

  return (
    <main className="mx-auto max-w-xl px-5 py-12 sm:py-18">
      <h1 className="mb-6 font-serif text-5xl tracking-tight">Packing list</h1>
      <section className="rounded-2xl border border-border bg-card p-5 sm:p-8" aria-label="Items">
        <form className="mb-6" onSubmit={addItem}>
          <label className="mb-2 block text-sm font-semibold" htmlFor="item-name">Item name</label>
          <div className="flex flex-col gap-2 sm:flex-row">
            <input id="item-name" value={name} onChange={(event) => setName(event.target.value)}
              className="min-w-0 flex-1 rounded-lg border border-border px-3 py-2 focus:outline-2 focus:outline-ring"
              maxLength={100} required />
            <Button type="submit" disabled={!name.trim()}>Add item</Button>
          </div>
        </form>
        <p className="mb-3 text-sm text-muted-foreground" role="status">{packed} of {items.length} packed</p>
        <ul className="divide-y divide-border">
          {items.map((item) => (
            <li key={item.id}>
              <label className="flex cursor-pointer items-center gap-3 py-3">
                <input type="checkbox" checked={item.packed} className="size-4 accent-primary"
                  onChange={(event) => {
                    const packed = event.currentTarget.checked
                    setItems((current) => current.map((entry) => entry.id === item.id ? { ...entry, packed } : entry))
                  }} />
                <span className={item.packed ? 'text-muted-foreground line-through' : undefined}>{item.name}</span>
              </label>
            </li>
          ))}
        </ul>
      </section>
    </main>
  )
}

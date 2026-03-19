import { reactive, watch } from 'vue'

export interface UseFiltersOptions<T> {
  defaults: T
  debounceMs?: number
  onChange?: (filters: T) => void
}

export function useFilters<T extends Record<string, unknown>>(options: UseFiltersOptions<T>) {
  const { defaults, debounceMs = 300, onChange } = options

  const filters = reactive<T>({ ...defaults }) as T

  let timer: ReturnType<typeof setTimeout> | null = null

  function applyNow() {
    if (timer) clearTimeout(timer)
    onChange?.(toRaw(filters))
  }

  function toRaw(obj: T): T {
    return JSON.parse(JSON.stringify(obj))
  }

  if (onChange) {
    watch(
      () => ({ ...filters }),
      () => {
        if (timer) clearTimeout(timer)
        timer = setTimeout(() => {
          onChange(toRaw(filters))
        }, debounceMs)
      },
      { deep: true },
    )
  }

  function reset() {
    const keys = Object.keys(defaults) as (keyof T)[]
    keys.forEach((key) => {
      ;(filters as Record<string, unknown>)[key as string] = defaults[key]
    })
    applyNow()
  }

  function setFilter<K extends keyof T>(key: K, value: T[K]) {
    ;(filters as Record<string, unknown>)[key as string] = value
  }

  return {
    filters,
    reset,
    setFilter,
    applyNow,
  }
}

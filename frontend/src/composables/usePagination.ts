import { ref, computed } from 'vue'

export interface PaginationOptions {
  defaultPage?: number
  defaultPageSize?: number
  pageSizes?: number[]
}

export function usePagination(options: PaginationOptions = {}) {
  const {
    defaultPage = 1,
    defaultPageSize = 20,
    pageSizes = [10, 20, 50, 100],
  } = options

  const page = ref(defaultPage)
  const pageSize = ref(defaultPageSize)
  const total = ref(0)

  const totalPages = computed(() => Math.ceil(total.value / pageSize.value))

  function handleCurrentChange(val: number) {
    page.value = val
  }

  function handleSizeChange(val: number) {
    pageSize.value = val
    page.value = 1
  }

  function reset() {
    page.value = defaultPage
    pageSize.value = defaultPageSize
    total.value = 0
  }

  return {
    page,
    pageSize,
    total,
    totalPages,
    pageSizes,
    handleCurrentChange,
    handleSizeChange,
    reset,
  }
}

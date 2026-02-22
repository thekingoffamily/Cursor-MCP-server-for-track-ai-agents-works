import { inject } from 'vue'

export function useI18n() {
  const locale = inject('locale')
  const setLocale = inject('setLocale')
  const t = inject('t')
  const LOCALES = inject('LOCALES')
  return { locale, setLocale, t, LOCALES }
}

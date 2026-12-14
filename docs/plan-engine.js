// At most six jobs, so we can inspect all 64 subsets and the next time threshold.
const planEngine = (() => {
  'use strict'

  function rank(eligible, slots) {
    const plans = [{keys: [], minutes: 0, points: 0}]
    for (const key of Object.keys(eligible).sort()) {
      const job = eligible[key]
      for (const plan of plans.slice()) {
        if (plan.keys.length < slots) {
          plans.push({
            keys: [...plan.keys, key],
            minutes: plan.minutes + job.minutes,
            points: plan.points + job.points
          })
        }
      }
    }
    // A–F are single-letter identifiers. Match decide.allocate's tuple ordering.
    return plans.sort((a, b) => {
      const left = a.keys.join(''), right = b.keys.join('')
      return b.points - a.points || a.minutes - b.minutes || (left < right ? -1 : left > right ? 1 : 0)
    })
  }

  function allocate(eligible, minutes, slots) {
    const [chosen, alternative = null] = rank(eligible, slots)
      .filter(p => p.minutes <= minutes).slice(0, 2)
      .map(p => ({...p, spare: minutes - p.minutes}))
    const tradeoff = alternative && {
      gain: chosen.keys.filter(k => !alternative.keys.includes(k)),
      give_up: alternative.keys.filter(k => !chosen.keys.includes(k)),
      extra_minutes: chosen.minutes - alternative.minutes,
      extra_points: chosen.points - alternative.points
    }
    return {chosen, alternative, tradeoff}
  }

  function nextBudget(eligible, slots, chosen) {
    const better = rank(eligible, slots).filter(p => p.points > chosen.points)
    return better.length ? Math.min(...better.map(p => p.minutes)) : null
  }

  return {allocate, nextBudget}
})()

if (typeof module !== 'undefined') module.exports = planEngine

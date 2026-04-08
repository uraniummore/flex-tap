export type ISO8601Date = string

export type Workout = {
  id: string
  date: ISO8601Date
  note: string | null
  exercises: Exercise[]
}

export type Exercise = {
  id: string
  name: string
  workoutId: string
  sets: SetModel[]
}

export type SetModel = {
  id: string
  weight: number
  reps: number
  exerciseId: string
}

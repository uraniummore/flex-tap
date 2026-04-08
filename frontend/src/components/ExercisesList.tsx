"use client"

import { useState } from "react"
import { Exercise, SetModel, Workout } from "../types"
import { BASE_URL } from "../settings"
import ExerciseForm from "./ExerciseForm"
import { ANIMATED_BUTTON_VERTICAL_CLASS } from "../sharedClasses"

const ExercisesList = ({ workout }: { workout: Workout }) => {
  const [exercises, setExercises] = useState<Exercise[]>(workout.exercises)

  const handleExerciseCreation = async (formData: FormData) => {
    const name = formData.get("name")
    const workoutId = workout.id

    const response = await fetch(`${BASE_URL}/api/exercises`, {
      method: "POST",
      body: JSON.stringify({ name, workout_id: workoutId }),
    })
    const data = await response.json()
    setExercises(oldExercises => [...oldExercises, data])
  }

  const handleExerciseDeletion = async (exerciseId: string) => {
    await fetch(`${BASE_URL}/api/exercises/${exerciseId}`, {
      method: "DELETE",
    })

    setExercises(oldExercises =>
      oldExercises.filter(exercise => exercise.id !== exerciseId),
    )
  }

  const handleSetCreation = async (formData: FormData) => {
    const weight = formData.get("weight")
    const reps = formData.get("reps")
    const exerciseId = formData.get("exerciseId")

    const response = await fetch(`${BASE_URL}/api/sets`, {
      method: "POST",
      body: JSON.stringify({ weight, reps, exercise_id: exerciseId }),
    })

    const data = await response.json()

    setExercises(oldExercises =>
      oldExercises.map(exercise => {
        if (exercise.id == exerciseId) {
          return { ...exercise, sets: [...exercise.sets, data] }
        }
        return exercise
      }),
    )
  }

  const handleSetDeletion = async (setId: string) => {
    await fetch(`${BASE_URL}/api/sets/${setId}`, {
      method: "DELETE",
    })

    setExercises(oldExercises =>
      oldExercises.map(exercise => ({
        ...exercise,
        sets: exercise.sets.filter(set => set.id !== setId),
      })),
    )
  }

  return (
    <>
      <div className="mt-4 mb-2 flex flex-row items-center justify-between">
        <h2 className="text-2xl font-bold">Exercises</h2>
        <ExerciseForm onSubmit={handleExerciseCreation} />
      </div>
      <div className="flex w-fit flex-col gap-4">
        {exercises.length > 0 ? (
          exercises.map((exercise: Exercise) => (
            <div key={exercise.id} className="w-full">
              <h3 className="bg-bgd-dark flex h-10 flex-row items-center justify-between rounded-t-md p-2 text-white">
                <span className="text-lg font-bold">{exercise.name}</span>
                <button
                  className="h-full hover:font-semibold"
                  onClick={() => handleExerciseDeletion(exercise.id)}
                >
                  Delete
                </button>
              </h3>
              <div className="flex flex-col">
                {exercise.sets.map((set: SetModel) => (
                  <div
                    key={set.id}
                    className="bg-bgd flex flex-row items-center justify-start border-b border-white nth-last-[2]:border-b-0"
                  >
                    <div className="ml-2 flex w-fit flex-row items-start gap-3">
                      <p>Weight: {set.weight}</p>
                      <p>Reps: {set.reps}</p>
                    </div>
                    <button
                      className={`${ANIMATED_BUTTON_VERTICAL_CLASS} ml-auto h-full py-1 pr-2 pl-4`}
                      onClick={() => handleSetDeletion(set.id)}
                    >
                      Delete
                    </button>
                  </div>
                ))}
                <form
                  action={handleSetCreation}
                  className="bg-bgd-dark flex flex-row items-center justify-between rounded-b-md px-3 py-1 text-white"
                >
                  <div className="[&>input]:border-background flex w-1/2 flex-row items-center justify-start gap-2 [&>input]:w-1/2 [&>input]:rounded-xs [&>input]:bg-white/10 [&>input]:text-center">
                    <input type="number" name="weight" required placeholder="Weight" />
                    <input type="number" name="reps" required placeholder="Reps" />
                  </div>
                  <input type="hidden" name="exerciseId" value={exercise.id} />
                  <button type="submit" className="h-full hover:font-bold">
                    Add Set
                  </button>
                </form>
              </div>
            </div>
          ))
        ) : (
          <h1>No exercises</h1>
        )}
      </div>
    </>
  )
}

export default ExercisesList

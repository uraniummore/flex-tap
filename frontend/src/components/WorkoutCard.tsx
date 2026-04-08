"use client"

import { Workout } from "../types"
import { DateTime } from "luxon"
import Link from "next/link"
import { useEffect, useState } from "react"

import { Button } from "@/components/ui/button"
import { Calendar } from "@/components/ui/calendar"
import { Field } from "@/components/ui/field"
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover"
import { format } from "date-fns"

type WorkoutCardProps = {
  cardClass: string
  buttonClass: string
  workout: Workout
  handleDeleteWorkout: (workoutId: string) => void
}

type RawDate = {
  year: number
  month: number
  day: number
}

const WorkoutCard = (props: WorkoutCardProps) => {
  const { workout, cardClass, buttonClass, handleDeleteWorkout } = props

  const [note, setNote] = useState<string>(workout.note || "- - - - -")

  const height = Math.ceil(note.length / 30)
  const maxHeight = 5
  const rows = Math.min(height, maxHeight)

  const getRawDate = (dateObject?: Date): RawDate => {
    const defaultDateObject = dateObject || new Date(Date.parse(workout.date))
    const [year, month, day] = [
      defaultDateObject.getUTCFullYear(),
      defaultDateObject.getUTCMonth(),
      defaultDateObject.getUTCDate(),
    ]

    return { year, month, day }
  }

  const { year, month, day }: RawDate = getRawDate()
  const [dateObject, setDateObject] = useState<Date>(new Date(year, month, day))

  return (
    <div className={cardClass}>
      <Field className="mx-auto w-44">
        <Popover>
          <PopoverTrigger asChild>
            <Button
              variant="outline"
              id="date-picker-simple"
              className="justify-start font-normal"
            >
              {dateObject ? format(dateObject, "PPP") : <span>Pick a date</span>}
            </Button>
          </PopoverTrigger>
          <PopoverContent className="w-auto p-0" align="start">
            <Calendar
              mode="single"
              selected={dateObject}
              onSelect={setDateObject}
              defaultMonth={dateObject}
              required
            />
          </PopoverContent>
        </Popover>
      </Field>
      <textarea
        className="focus:bg-bgd-dark/70 w-8/10 max-w-[250px] cursor-pointer resize-none rounded-sm text-center outline-none focus:text-white"
        rows={rows}
        name="note"
        value={note}
        onChange={e => setNote(e.target.value)}
      ></textarea>
      <div className="flex w-9/10 flex-row justify-between">
        <Link className={buttonClass} href={`/workouts/${workout.id}`}>
          View
        </Link>
        <button onClick={() => handleDeleteWorkout(workout.id)} className={buttonClass}>
          Delete
        </button>
      </div>
    </div>
  )
}

export default WorkoutCard

import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import DiceRoller from '../DiceRoller'

describe('DiceRoller', () => {
  it('should render dice roller button', () => {
    render(<DiceRoller onRoll={vi.fn()} disabled={false} />)
    
    const button = screen.getByRole('button')
    expect(button).toBeInTheDocument()
    expect(button).not.toBeDisabled()
  })

  it('should be disabled when disabled prop is true', () => {
    render(<DiceRoller onRoll={vi.fn()} disabled={true} />)
    
    const button = screen.getByRole('button')
    expect(button).toBeDisabled()
  })

  it('should call onRoll when clicked', () => {
    const handleRoll = vi.fn()
    render(<DiceRoller onRoll={handleRoll} disabled={false} />)
    
    const button = screen.getByRole('button')
    fireEvent.click(button)
    
    expect(handleRoll).toHaveBeenCalledTimes(1)
  })

  it('should not call onRoll when disabled', () => {
    const handleRoll = vi.fn()
    render(<DiceRoller onRoll={handleRoll} disabled={true} />)
    
    const button = screen.getByRole('button')
    fireEvent.click(button)
    
    expect(handleRoll).not.toHaveBeenCalled()
  })

  it('should display last roll when provided', () => {
    render(<DiceRoller onRoll={vi.fn()} disabled={false} lastRoll={15} />)
    
    expect(screen.getByText(/15/)).toBeInTheDocument()
  })

  it('should animate when rolling', async () => {
    const { rerender } = render(<DiceRoller onRoll={vi.fn()} disabled={false} />)
    
    // Trigger animation by providing isRolling prop
    rerender(<DiceRoller onRoll={vi.fn()} disabled={false} isRolling={true} />)
    
    // Check for animation class or state
    const button = screen.getByRole('button')
    expect(button).toHaveAttribute('aria-busy', 'true')
  })

  it('should display roll history when provided', () => {
    const history = [10, 15, 8, 20]
    render(<DiceRoller onRoll={vi.fn()} disabled={false} rollHistory={history} />)
    
    // Check that history is displayed
    history.forEach(roll => {
      expect(screen.getByText(roll.toString())).toBeInTheDocument()
    })
  })
})


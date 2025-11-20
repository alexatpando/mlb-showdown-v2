import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import Scoreboard from '../Scoreboard'

describe('Scoreboard', () => {
  const mockGameState = {
    home_score: 5,
    away_score: 3,
    current_inning: 7,
    inning_half: 'top',
    outs: 2,
    home_team: { name: 'Yankees', abbreviation: 'NYY' },
    away_team: { name: 'Red Sox', abbreviation: 'BOS' },
  }

  it('should render team names', () => {
    render(<Scoreboard gameState={mockGameState} />)
    
    expect(screen.getByText(/Yankees/i)).toBeInTheDocument()
    expect(screen.getByText(/Red Sox/i)).toBeInTheDocument()
  })

  it('should display current scores', () => {
    render(<Scoreboard gameState={mockGameState} />)
    
    expect(screen.getByText('5')).toBeInTheDocument()
    expect(screen.getByText('3')).toBeInTheDocument()
  })

  it('should display current inning', () => {
    render(<Scoreboard gameState={mockGameState} />)
    
    expect(screen.getByText(/7/)).toBeInTheDocument()
    expect(screen.getByText(/top/i)).toBeInTheDocument()
  })

  it('should display number of outs', () => {
    render(<Scoreboard gameState={mockGameState} />)
    
    expect(screen.getByText(/2.*out/i)).toBeInTheDocument()
  })

  it('should highlight batting team', () => {
    render(<Scoreboard gameState={mockGameState} />)
    
    // Top of inning means away team is batting
    const awayTeamElement = screen.getByText(/Red Sox/i).closest('div')
    expect(awayTeamElement).toHaveClass(/batting|active/i)
  })

  it('should display bottom of inning correctly', () => {
    const bottomInningState = {
      ...mockGameState,
      inning_half: 'bottom',
    }
    
    render(<Scoreboard gameState={bottomInningState} />)
    
    expect(screen.getByText(/bottom/i)).toBeInTheDocument()
    
    // Bottom of inning means home team is batting
    const homeTeamElement = screen.getByText(/Yankees/i).closest('div')
    expect(homeTeamElement).toHaveClass(/batting|active/i)
  })

  it('should handle tied game', () => {
    const tiedState = {
      ...mockGameState,
      home_score: 5,
      away_score: 5,
    }
    
    render(<Scoreboard gameState={tiedState} />)
    
    expect(screen.getByText('5')).toBeInTheDocument()
    // Both scores should be visible and equal
  })

  it('should display extra innings', () => {
    const extraInningsState = {
      ...mockGameState,
      current_inning: 12,
    }
    
    render(<Scoreboard gameState={extraInningsState} />)
    
    expect(screen.getByText(/12/)).toBeInTheDocument()
  })

  it('should handle zero outs', () => {
    const noOutsState = {
      ...mockGameState,
      outs: 0,
    }
    
    render(<Scoreboard gameState={noOutsState} />)
    
    expect(screen.getByText(/0.*out/i)).toBeInTheDocument()
  })

  it('should show inning indicator dots/triangles', () => {
    render(<Scoreboard gameState={mockGameState} />)
    
    // Look for inning indicator (▲ for top, ▼ for bottom)
    const indicators = screen.getAllByText(/▲|▼/)
    expect(indicators.length).toBeGreaterThan(0)
  })
})


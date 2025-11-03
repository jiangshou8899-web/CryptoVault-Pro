import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { Provider } from 'react-redux';
import { BrowserRouter } from 'react-router-dom';
import configureStore from 'redux-mock-store';
import { PortfolioPage } from '../../pages/PortfolioPage';

const mockStore = configureStore([]);

describe('Portfolio Integration Tests', () => {
  let store: any;

  beforeEach(() => {
    store = mockStore({
      portfolio: {
        portfolios: [
          {
            id: 1,
            name: 'Test Portfolio',
            description: 'A test portfolio',
            total_value: 10000,
            profit_loss_percentage: 5.5
          }
        ],
        loading: false,
        error: null
      }
    });

    store.dispatch = jest.fn();
  });

  test('renders portfolio page with existing portfolios', async () => {
    render(
      <Provider store={store}>
        <BrowserRouter>
          <PortfolioPage />
        </BrowserRouter>
      </Provider>
    );

    expect(screen.getByText('投资组合')).toBeInTheDocument();
    expect(screen.getByText('Test Portfolio')).toBeInTheDocument();
    expect(screen.getByText('$10,000.00')).toBeInTheDocument();
    expect(screen.getByText('+5.5%')).toBeInTheDocument();
  });

  test('shows create portfolio form when button is clicked', async () => {
    render(
      <Provider store={store}>
        <BrowserRouter>
          <PortfolioPage />
        </BrowserRouter>
      </Provider>
    );

    fireEvent.click(screen.getByText('创建投资组合'));

    await waitFor(() => {
      expect(screen.getByText('创建新投资组合')).toBeInTheDocument();
    });

    expect(screen.getByLabelText('投资组合名称 *')).toBeInTheDocument();
    expect(screen.getByLabelText('描述')).toBeInTheDocument();
  });

  test('submits create portfolio form', async () => {
    render(
      <Provider store={store}>
        <BrowserRouter>
          <PortfolioPage />
        </BrowserRouter>
      </Provider>
    );

    fireEvent.click(screen.getByText('创建投资组合'));

    await waitFor(() => {
      expect(screen.getByText('创建新投资组合')).toBeInTheDocument();
    });

    fireEvent.change(screen.getByLabelText('投资组合名称 *'), {
      target: { value: 'New Test Portfolio' }
    });

    fireEvent.change(screen.getByLabelText('描述'), {
      target: { value: 'A new test portfolio' }
    });

    fireEvent.click(screen.getByText('创建投资组合'));

    expect(store.dispatch).toHaveBeenCalled();
  });
});
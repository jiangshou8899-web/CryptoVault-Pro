import React from 'react';
import styled from 'styled-components';

interface TableProps {
  headers: string[];
  data: any[][];
  onRowClick?: (rowIndex: number) => void;
  striped?: boolean;
  hoverable?: boolean;
}

const TableContainer = styled.div`
  overflow-x: auto;
`;

const StyledTable = styled.table`
  width: 100%;
  border-collapse: collapse;
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
`;

const TableHead = styled.thead`
  background: #f9fafb;
`;

const TableHeader = styled.th`
  padding: 12px 16px;
  text-align: left;
  font-weight: 600;
  color: #6b7280;
  font-size: 14px;
  border-bottom: 1px solid #e5e7eb;
`;

const TableBody = styled.tbody``;

const TableRow = styled.tr<{ 
  onClick?: () => void; 
  striped?: boolean; 
  hoverable?: boolean;
  rowIndex?: number;
}>`
  border-bottom: 1px solid #f3f4f6;
  
  ${({ striped, rowIndex }) => striped && rowIndex && rowIndex % 2 === 0 && `
    background: #f9fafb;
  `}
  
  ${({ hoverable }) => hoverable && `
    &:hover {
      background: #f3f4f6;
      cursor: pointer;
    }
  `}
  
  &:last-child {
    border-bottom: none;
  }
`;

const TableData = styled.td`
  padding: 12px 16px;
  font-size: 14px;
  color: #374151;
  border-bottom: 1px solid #f3f4f6;
  
  &:last-child {
    border-bottom: none;
  }
`;

export const Table: React.FC<TableProps> = ({ 
  headers, 
  data, 
  onRowClick,
  striped = false,
  hoverable = false
}) => {
  return (
    <TableContainer>
      <StyledTable>
        <TableHead>
          <tr>
            {headers.map((header, index) => (
              <TableHeader key={index}>{header}</TableHeader>
            ))}
          </tr>
        </TableHead>
        <TableBody>
          {data.map((row, rowIndex) => (
            <TableRow 
              key={rowIndex}
              onClick={() => onRowClick?.(rowIndex)}
              striped={striped}
              hoverable={hoverable}
              rowIndex={rowIndex}
            >
              {row.map((cell, cellIndex) => (
                <TableData key={cellIndex}>{cell}</TableData>
              ))}
            </TableRow>
          ))}
        </TableBody>
      </StyledTable>
    </TableContainer>
  );
};